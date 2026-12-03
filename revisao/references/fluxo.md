# Fluxo do orquestrador — fonte única

## 1. Capturar o diff

| Modo | Comandos | Cabeçalho do relatório |
|---|---|---|
| git | `git status`; `git diff` + `git diff --cached`; `git log --oneline -5` | `Revisão das alterações não commitadas (N arquivos). X achados, <resumo>.` |
| branch | `git diff <base>...HEAD` + `git log <base>..HEAD --oneline` | `Revisão da branch <atual> vs <base> (N arquivos, M commits). X achados, <resumo>.` |
| ponto fixo | valida `git rev-parse <ponto>`; `git diff <ponto>...HEAD` + `git log <ponto>..HEAD --oneline` | `Revisão desde <ponto> (N arquivos, M commits). X achados, <resumo>.` |

**Base do modo branch**, nesta ordem: 2º token do `args`; `git config --get branch.<atual>.base`; upstream (`@{u}`) só se apontar para outra branch; reflog `branch: Created from <base>`. Nunca assumir `main`/`master`. Indeterminável → parar e pedir `/revisao branch <base>`.

- Diff vazio → avisar e parar.
- Diff trivial (só lockfile, gerado, vendored) → `Nenhum achado — diff trivial`, sem agents.

## 2. MR existente (se houver MR/PR ligada à branch)

Via skill `mr` (somente leitura):

- **Estado:** fechada, mergeada ou já revisada por você sem commit novo depois → avisar e perguntar se segue. Rascunho → seguir e citar no cabeçalho.
- **Comentários existentes:** leia todas as discussões (gerais e de linha), com autor e se estão resolvidas. Elas viram entrada do orquestrador:
  - achado novo igual a comentário já feito → **não repetir**; citar em `Comentários anteriores`;
  - comentário antigo marcado resolvido → conferir no código atual se foi resolvido de verdade;
  - comentário antigo aberto → conferir se ainda vale.
- **Revisão incremental:** se você já revisou antes, os agents recebem o diff inteiro, mas o relatório destaca o que mudou desde a revisão anterior (`git log <sha-revisado>..HEAD`).

## 3. Preparar o contexto (uma vez, compartilhado)

1. **Guias do repo:** `AGENTS.md`, `CLAUDE.md` e `REVIEW.md` da raiz e de cada pasta de arquivo tocado. Regra só vale para arquivo cujo caminho começa pela pasta do guia. `REVIEW.md` calibra severidade.
2. **Preferências globais do usuário:** `~/.claude/CLAUDE.md` e `~/.codex/AGENTS.md` (se existirem), em especial seções por projeto (ex.: módulo descontinuado que não bloqueia). Achado só de área declarada descontinuada → vira menção breve, nunca `bloqueia`/`importante`.
3. **Dor da mudança:** descrição da MR, mensagens de commit, ticket citado (skill `chamado-tomticket` para `tt-XXXX`) e spec em `docs/`/`openspec/`.
4. **Resumo:** 1-2 frases do que o diff faz.
5. **Tipos de arquivo tocados:** marque se há frontend (`.js/.ts/.vue/.jsx/.tsx/.css/.blade.php` com JS, templates), manifesto de dependência (`composer.json`, `package.json`, lockfiles, `requirements`, `go.mod`) e regra de negócio/fiscal (pedido, estoque, pagamento, nota, imposto, preço, cadastro).

## 4. Gates e testes (orquestrador, em paralelo com os agents)

- Aplicar `gates.md` (tamanho, mistura, descrição).
- **Rodar a suíte completa** (exceto nível rápido), sempre dentro do container do projeto quando houver. Comando, nesta ordem: `Makefile`, `AGENTS.md`/`CLAUDE.md`/`README.md`, `package.json`, `composer.json`, `pyproject.toml`, `cargo`, `test.sh`. Falha causada pelo diff = achado `bloqueia`. Sem como rodar → `testes não executados — <motivo>`.

## 5. Escolher o nível (custo proporcional ao risco)

Conte as linhas alteradas (`git diff --shortstat`, sem lockfile/gerado) e use as marcas do passo 3.

| Nível | Quando | Agents |
|---|---|---|
| **rápido** | `args` = `rapida`/`rápida` | Batedor + Detetive. Sem testes, sem pesquisa online, sem Perito (orquestrador confere direto). |
| **pequeno** | ≤50 linhas e não toca regra de negócio/fiscal | 1 **Generalista** (`agents/generalista.md`) |
| **médio** | 51–300 linhas, ou ≤50 que toca regra | Batedor + Detetive + Fiscal (1 instância, foco A+B) + Analista se houver dor + Negócio se toca regra + Frontend se toca frontend |
| **completo** | >300 linhas, ou toca regra fiscal/pagamento/estoque/permissão | todos: Fiscal (1 ou 2) + Batedor + Arquiteto + Detetive + Analista + condicionais |

- **Fiscal com 1 ou 2 instâncias:** 2 só no nível completo **e** quando os guias aplicáveis somam mais de ~150 linhas; senão 1 instância cobre foco A+B.
- O usuário pode forçar: `/revisao completa ...` ou `/revisao rapida ...`.
- Cite o nível no cabeçalho do relatório.

## 6. Lançar os agents (paralelo, somente leitura)

**CLI, modelo e esforço de cada agent:** `motores.md`. Nunca use combinação fora da tabela de lá.

| Agent | Quando (dentro do nível) | Recebe |
|---|---|---|
| Generalista | nível pequeno | diff, resumo, dor, guias, arquivos completos, repo |
| Fiscal (1 ou 2) | médio e completo | diff, resumo, guias, arquivos completos |
| Batedor | sempre | diff, resumo (sem arquivos completos) |
| Arquiteto | sempre | diff, resumo, dor, arquivos completos, repo |
| Detetive | sempre | diff, resumo, dor, arquivos completos, repo, `git blame`/`log` |
| Analista | há dor (MR, ticket ou spec) | diff, commits, dor completa, repo |
| Negócio | diff toca regra de negócio ou fiscal | diff, resumo, dor, arquivos completos, repo, internet |
| Frontend | diff toca frontend | diff, resumo, arquivos completos, repo |

Todos recebem também: comentários já existentes na MR (para não repetir) e as preferências globais do passo 3.

Prompt de cada um: `Leia references/agents/contrato.md e references/agents/<nome>.md (caminho absoluto da skill) e siga-os.` + a entrada da tabela. Nunca colar o arquivo de outro agent.

Sem dor → não lance o Analista; relatório diz `Pedido não conferido — sem descrição/ticket/spec.`
Agent indisponível → não repetir a chamada; faça aquela parte você mesmo, lendo o arquivo daquele agent.

## 7. Pesquisar dúvidas (uma vez, centralizado)

Junte as `Dúvidas` devolvidas por todos os agents, remova repetidas e pesquise **uma vez** cada (repo, `context7`, internet; fonte primária). Resposta encontrada → vira achado (vai ao Perito) ou é descartada com motivo. Só o que depende de **decisão interna da empresa** vai para `Perguntas para o time`.

## 8. Validar (Perito em lote)

**1 Perito por agent que trouxe achados**, recebendo a lista inteira daquele agent (não 1 por achado). Achado `bloqueia` → Perito próprio, isolado. Nível rápido → sem Perito: confira você mesmo cada achado no código. Perito indisponível → confira você mesmo.

## 9. Filtrar, deduplicar e ordenar

Descarte:
- pré-existente ou fora do diff;
- parece bug mas está correto;
- o que linter/formatador já pega;
- silenciado por `lint-ignore`/`eslint-disable`;
- gosto pessoal sem regra escrita nem checagem que o cubra;
- igual a comentário já existente na MR (vai para `Comentários anteriores`).

**Não** descarte por ser pequeno: achado `menor` confirmado entra.

Mesma causa no mesmo trecho → fica o de maior confiança.

Ordem: `bloqueia` > `importante` > `menor`. Todo achado validado entra, sem teto e sem agrupar à força.

## 10. Entregar

Formato em `saida.md`.

## Regras rígidas

- **Somente leitura:** nunca `Write`/`Edit`, nunca script que altere arquivo, nunca commit, nunca aplicar correção.
- **Nunca ficar com dúvida:** dúvida técnica, de framework, de legislação ou de mercado se resolve pesquisando (repo, docs oficiais, internet). Só decisão interna da empresa vira pergunta.
- **Achado provisório não é comunicado** antes do Perito confirmar.
- **Resumo fiel:** nunca dizer "já corrigido".
- **Ação externa** (comentar em MR, push, criar MR) só com `S` explícito do usuário para aquela ação. Mostrar o texto exato antes. Permissão vale uma vez.
- **Worktree:** se depois pedirem ação Git, confirme o destino (`pwd`, `git rev-parse --show-toplevel`) antes.
