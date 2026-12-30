# Referência — Orca IDE, worktrees e containers

No Orca, **1 branch = 1 worktree** (uma pasta própria, com terminal e, quando o projeto usa Docker, **container próprio**). A pilha de branches do plano (Passo 2.5) precisa aparecer no Orca com a **mesma hierarquia pai → filho** do grafo de `../templates/mr-plan.md`.

## Detectar

Está no Orca quando `ORCA_AGENT_SESSION_ID` existe e `orca worktree current --json` responde `ok: true`. Guarde do resultado: `worktree.id`, caminho e branch atual (`git branch --show-current`).

Fora do Orca → seguir o fluxo normal (`git checkout -b`) e ignorar este arquivo.

## Regras

- **Nunca `git checkout -b` / `git switch` na worktree atual** para criar branch do plano: isso troca a branch de uma worktree que o Orca já mostra com outro nome. Cada branch nova nasce em **worktree nova** via `orca worktree create`.
- **A worktree atual fica com a unidade cuja base é a branch dela** (a mais baixa da pilha que parte dali). Se ela está na base (`main`/`master`) e o projeto proíbe commit na base (Ello), todas as unidades vão para worktrees novas.
- **Hierarquia sempre explícita:** passe `--parent-worktree` em toda criação. Nunca dependa da inferência automática do Orca.
  - Branch que sai da base → pai = worktree da base (a atual, se estiver na base; senão `--parent-worktree current`).
  - Branch empilhada sobre `X` → `--base-branch X --parent-worktree branch:X`.
  - Branch independente, irmã → mesmo pai da irmã.
- **Destino que já existe:** não recrie. Ajuste o pai com `orca worktree set --worktree branch:<filha> --parent-worktree branch:<pai> --json` e `git config branch.<filha>.base <pai>`, quando a dependência estiver provada no código.
- **Ordem:** da base ao topo. O filho só é criado **depois** do commit do pai (o `--base-branch` precisa do commit dele; as worktrees compartilham as refs locais).
- **Nome:** `--name` e `--branch` iguais ao nome da branch do plano (padrão de `mr-plan.md`).
- **Sem push nem MR aqui.** Ligar MR à worktree (`orca worktree set --gitlab-mr`) é da skill `mr`.

## Criar cada worktree

```bash
orca worktree create --name <branch> --branch <branch> \
  --base-branch <base-ou-branch-pai> --parent-worktree <seletor-do-pai> --json
```

Guarde o caminho da worktree criada (`result.worktree.path` ou `orca worktree show --worktree branch:<branch> --json`). Falhou → **pare** e mostre o erro; não caia para `git checkout -b` em silêncio.

## Levar a fatia de cada unidade (pendentes moram na worktree atual)

1. **Backup antes de tudo**, na worktree atual: `git diff HEAD > <scratchpad>/pendentes-original.patch` e `git stash create` (anote o SHA; não altera nada).
2. Para cada unidade que vai para outra worktree:
   - Na worktree atual, monte só os hunks da unidade no índice (`git add -p` / partição cirúrgica), gere `git diff --cached --binary > <scratchpad>/<branch>.patch` e limpe o índice (`git restore --staged .`). Arquivo novo da unidade: inclua com `git add -N` antes.
   - Na worktree nova: `git apply --index <scratchpad>/<branch>.patch`, confira `git diff --cached --stat`, siga os Passos 3–5 (mensagem, confirmação, commit).
   - Depois do commit **e** da suíte verde na worktree nova, remova a fatia da worktree atual: `git apply -R <scratchpad>/<branch>.patch`.
3. A unidade que fica na worktree atual é commitada ali, normalmente.
4. **Conferência de soma:** os patches aplicados + o commit da worktree atual = `pendentes-original.patch` (nenhuma linha a mais ou a menos). Worktree atual termina com `git status` limpo.

## Containers e testes

- **Cada worktree roda a suíte no próprio container**, a partir do caminho dela (ex.: `cd <caminho-da-worktree> && make up && make teste`, ou o comando do `AGENTS.md`/`Makefile`). Nunca teste a branch X no container de outra worktree — o código montado é outro.
- Container da worktree nova ainda não existe → suba antes de testar (`make up` ou equivalente). Projetos com nome de container por worktree (ex.: `APP_NAME_SLUG`) não conflitam.
- Suíte vermelha → pare naquela worktree, mostre a falha, não crie os filhos.
- No fim, liste os containers que subiu e **pergunte** se pode derrubá-los (`make down`). Não derrube sem `S`.

## Resultado esperado no Orca

A barra lateral do Orca mostra a mesma árvore do grafo do plano: base → filhas → netas, cada uma com sua branch e seu commit, todas verdes. Confira com `orca worktree ps --json` (ou `list`) antes de declarar pronto.
