# Atualizar a branch antes da revisão

Só o coordenador, uma vez por rodada. Objetivo: revisar a branch sobre o pai atual sem perder nada local. Nunca faça push, `reset --hard`, `clean`, ou operação forçada. A limpeza fica em `limpeza.md`, depois da atualização.

## 1. Fotografar e buscar

1. Confira `git status --porcelain=v2 --branch`, `git worktree list --porcelain` e a branch atual. Se houver conflito, rebase em andamento ou revisor ativo, não mexa.
2. **Antes do fetch**, guarde as pontas com `git for-each-ref --format='%(refname) %(objectname) %(upstream)' refs/heads refs/remotes`.
3. Rode `git fetch --prune --no-prune-tags <remoto>`. Se os refspecs espelham branches locais ou tags, não faça prune. Se o fetch falhar, não faça rebase com referências antigas: revise a versão local e avise que a base pode estar desatualizada. Projeto sem remoto: avise e siga.
4. HEAD destacado: só fetch.

## 2. Descobrir a cadeia

Comece pela branch atual e suba de pai em pai até a principal, com `escopo.py`, `branch.<nome>.base`, destino da MR, Orca e reflog de cada branch. Ligação fraca exige confirmação pela MR ou pelo histórico. Se continuar ambígua, não faça rebase: revise com a base confirmada e informe a ligação que falta.

Guarde o **limite antigo** de cada filha antes de mover o pai: `git merge-base --all <pai-antigo> <filha>`, se for único. Pai já reescrito: confira o reflog e `git merge-base --fork-point`. Commit antigo do pai não pode ser reaplicado na filha.

**Pai já integrado:** confirme pela MR e pela ancestralidade, ou pelos patches em caso de squash. Branch remota ausente não prova integração. Confirmado, a principal vira o novo pai da filha. Atualize `branch.<nome>.base` se ele existir. O pai só é limpo depois que a filha estiver atualizada e conferida.

## 3. Atualizar, da principal até a atual

Trabalhe na worktree de cada branch com `git -C`. Branch sem worktree: use uma temporária fora do projeto, criada e removida por você. Não toque em worktree alheia ocupada ou com mudanças, nem em irmãs.

1. **Principal:** `git merge --ff-only <remoto>/<principal>`. À frente: preserve. Divergiu: pare e informe. Nunca a reescreva.
2. **Remota da própria filha:** avanço linear entra por fast-forward. Se a branch atual divergiu da remota, siga `wip.md`. Se foi um ancestral, não descarte nem duplique commits: informe.
3. **Pai:** se já é ancestral, nada a fazer. Se basta avançar, `--ff-only`. Senão:

```bash
git rebase --no-update-refs --no-autostash --onto <pai-atualizado> <limite-antigo>
```

Preserve merges relevantes com `--rebase-merges`. Confira com `git range-diff` e `git merge-base --is-ancestor`. Confira todas as ligações, mesmo com a principal em dia.

## 4. Proteger o trabalho local

- Antes de reescrever, guarde cada ponta em `refs/revisao/<id>/`. Apague só as referências que você criou, depois de conferir o resultado.
- Com edições, use `git stash push --include-untracked -m <id-único>` e guarde o SHA. Antes de mover a ponta, confira se a operação sobrescreveria arquivos ignorados ou submódulos.
- Restaure com `git stash apply --index <sha>`, inclusive em falha. Compare stage, disco e arquivos novos com o estado inicial. Só então remova essa entrada, identificada pelo SHA. Nunca use `pop`.
- Conflito no rebase: aborte só o que você iniciou, restaure e informe a ligação afetada. Não escolha um lado automaticamente.
- Restauração com conflito: mantenha a cópia, diga onde está e deixe a revisão pendente.

Ao final, confirme que está na branch e na pasta originais. Relate em uma frase o que mudou.
