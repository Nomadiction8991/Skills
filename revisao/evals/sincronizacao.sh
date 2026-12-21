#!/usr/bin/env bash
# Ensaio dos comandos de sincronizacao.md em clones descartáveis.
set -euo pipefail
unset GIT_DIR GIT_WORK_TREE GIT_COMMON_DIR GIT_INDEX_FILE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_CONFIG GIT_CONFIG_PARAMETERS GIT_CONFIG_COUNT
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_AUTHOR_NAME=Teste GIT_COMMITTER_NAME=Teste
export GIT_AUTHOR_EMAIL=teste@example.org GIT_COMMITTER_EMAIL=teste@example.org
git init -q --bare -b main "$tmp/remoto"
git init -q -b main "$tmp/repo"
cd "$tmp/repo"
git remote add origin "$tmp/remoto"
gravar_commit() {
    echo "$1" > "$1"
    git add -- "$1"
    git commit -qm "$1"
}
gravar_commit inicio
git push -qu origin main
git clone -q "$tmp/remoto" "$tmp/outro"
git branch integrada
git branch removida
git push -qu origin integrada removida
git switch -qc exclusiva
gravar_commit exclusivo
git push -qu origin exclusiva
git -C "$tmp/outro" push -q origin --delete removida exclusiva
git switch -qc filho-3 main
gravar_commit irma
irma=$(git rev-parse HEAD)
git switch -qc filho-1 main
gravar_commit pai
git switch -qc filho-2
gravar_commit filha
git worktree add -q "$tmp/main" main
git worktree add -q "$tmp/pai" filho-1
git config rebase.updateRefs true
git branch outra-no-pai filho-1
pai_antigo=$(git rev-parse filho-1)
limite=$(git merge-base filho-1 HEAD)
echo stage >> filha
git add filha
echo local >> filha
echo novo > novo
estado=$(git status --porcelain)
(cd "$tmp/outro" && gravar_commit atualizacao && git push -q origin main)
git fetch -q --prune --no-prune-tags origin
git -C "$tmp/main" merge -q --ff-only origin/main
git -C "$tmp/pai" rebase -q --no-update-refs --no-autostash --onto main "$(git merge-base main filho-1)"
git stash push -qu -m ensaio
copia=$(git rev-parse refs/stash)
git rebase -q --no-update-refs --no-autostash --onto filho-1 "$limite"
git stash apply -q --index "$copia"
test "$(git rev-parse refs/stash)" = "$copia"
git stash drop -q 'stash@{0}'
test "$(git status --porcelain)" = "$estado"
test "$(git show :filha)" = $'filha\nstage'
test "$(cat filha)" = $'filha\nstage\nlocal'
test "$(cat novo)" = novo
test "$(git branch --show-current)" = filho-2
test "$(git rev-list --count filho-1..HEAD)" = 1
test "$(git rev-parse outra-no-pai)" = "$pai_antigo"
test "$(git rev-parse filho-3)" = "$irma"
git merge-base --is-ancestor origin/main filho-1
git merge-base --is-ancestor filho-1 HEAD
echo 'OK cadeia, irmã, stage, alterações locais e novos'

for nome in integrada removida exclusiva; do
    if git merge-base --is-ancestor "refs/heads/$nome" refs/remotes/origin/main; then
        git branch -qd -- "$nome"
    fi
done
test -z "$(git branch --list integrada removida)"
test -n "$(git branch --list exclusiva)"
test -z "$(git branch -r --list origin/removida origin/exclusiva)"
echo 'OK prune e limpeza com preservação de commits exclusivos'

(cd "$tmp/pai" && gravar_commit so-pai)
git fetch -q --prune --no-prune-tags origin
test "$(git rev-parse main)" = "$(git rev-parse origin/main)"
limite=$(git merge-base filho-1 HEAD)
git stash push -qu -m segundo
git rebase -q --no-update-refs --no-autostash --onto filho-1 "$limite"
git stash apply -q --index 'stash@{0}'
test "$(git status --porcelain)" = "$estado"
git merge-base --is-ancestor filho-1 HEAD
test "$(git rev-list --count filho-1..HEAD)" = 1
echo 'OK avanço apenas do pai'

filha=$(git rev-parse filho-2)
git worktree add -q "$tmp/irma" filho-3
git -C "$tmp/irma" rebase -q --no-update-refs --no-autostash --onto main "$(git merge-base main filho-3)"
git merge-base --is-ancestor main filho-3
test "$(git rev-list --count main..filho-3)" = 1
test "$(git rev-parse filho-2)" = "$filha"
echo 'OK irmã direta da main'

# A filha já adiciona "filha". A mesma adição com outro conteúdo no pai conflita.
(cd "$tmp/pai" && echo conflito > filha && git add filha && git commit -qm conflito)
limite=$(git merge-base filho-1 HEAD)
git stash push -qu -m conflito
copia=$(git rev-parse refs/stash)
if git rebase --no-update-refs --no-autostash --onto filho-1 "$limite" > "$tmp/log" 2>&1; then
    echo 'Esperava conflito no rebase' >&2
    exit 1
fi
test -n "$(git ls-files -u)"
git rebase --abort
git stash apply -q --index "$copia"
test "$(git branch --show-current)" = filho-2
test "$(git rev-parse HEAD)" = "$filha"
test "$(git status --porcelain)" = "$estado"
test "$(git show :filha)" = $'filha\nstage'
test "$(cat filha)" = $'filha\nstage\nlocal'
test "$(cat novo)" = novo
echo 'OK conflito, aborto e restauração das três camadas'

# Clones separados com mudanças reais dos dois lados e um arquivo parcialmente preparado.
for caso in sucesso resolver abortar; do
    git clone -q "$tmp/remoto" "$tmp/$caso"
    cd "$tmp/$caso"
    git switch -qc "tarefa-$caso"
    gravar_commit base
    git push -qu origin HEAD
    limite=$(git rev-parse HEAD)
    (
        cd "$tmp/outro"
        git fetch -q origin
        git switch -qc "tarefa-$caso" --track "origin/tarefa-$caso"
        gravar_commit remoto
        if test "$caso" != sucesso; then
            echo remoto >> base
            git commit -qam remoto
        fi
        git push -q origin HEAD
    )
    gravar_commit somente-local
    real=$(git rev-parse HEAD)
    git fetch -q --prune origin
    destino=$(git rev-parse '@{u}')
    echo preparado >> somente-local
    git add somente-local
    echo disco >> somente-local
    echo novo > novo
    if test "$caso" != sucesso; then echo local >> base; fi
    git status --porcelain > "$tmp/status"
    git diff --cached > "$tmp/index"
    git commit -qm "WIP revisao $caso stage"
    git add -A -- somente-local novo base
    git commit -qm "WIP revisao $caso local"
    git update-ref "refs/revisao/$caso/wip" HEAD
    original=$(git rev-parse HEAD)
    if git rebase -q --no-update-refs --no-autostash --empty=keep --onto "$destino" "$limite" > "$tmp/log" 2>&1; then
        test "$caso" = sucesso
    else
        test "$(git diff --name-only --diff-filter=U)" = base
        if test "$caso" = resolver; then
            printf 'base\nremoto\nlocal\n' > base
            git add -- base
            GIT_EDITOR=true git rebase --continue > "$tmp/log" 2>&1
        else
            test "$caso" = abortar
            git rebase --abort
        fi
    fi
    test "$(git log -1 --format=%s)" = "WIP revisao $caso local"
    test "$(git log -1 --format=%s HEAD^)" = "WIP revisao $caso stage"
    test "$(git log -1 --format=%s HEAD~2)" = somente-local
    git reset -q --mixed "$(git rev-parse HEAD^)"
    git reset -q --soft "$(git rev-parse HEAD^)"
    git status --porcelain | cmp "$tmp/status" -
    git diff --cached | cmp "$tmp/index" -
    test "$(cat somente-local)" = $'somente-local\npreparado\ndisco'
    test "$(cat novo)" = novo
    test "$(git rev-parse '@{u}')" = "$destino"
    if test "$caso" = abortar; then
        test "$(git rev-parse HEAD)" = "$real"
        test "$(cat base)" = $'base\nlocal'
    else
        git merge-base --is-ancestor "$destino" HEAD
        test "$(git rev-list --count "$destino"..HEAD)" = 1
        if test "$caso" = resolver; then test "$(cat base)" = $'base\nremoto\nlocal'; fi
    fi
    git update-ref -d "refs/revisao/$caso/wip" "$original"
    echo "OK divergência com WIP, caso $caso"
done
