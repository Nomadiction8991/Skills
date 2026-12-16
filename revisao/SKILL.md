---
name: revisao
description: "Revisa código como revisor sênior antes do merge em modo somente leitura. This skill should be used when the user says 'revisa isso', 'olha o que vai pro MR', 'está pronto pra mergear?', 'revisa a branch', 'revisa esse diff/commit', 'pode revisar', 'review' — mesmo sem /revisao. Be sure to use this skill whenever a diff, branch or commit needs senior review before merge, even if the user doesn't type /revisao or says it in natural language. Do NOT use for committing changes or creating MRs — read-only review."
argument-hint: "[git | branch [base] | <sha|tag>]"
allowed-tools: Read Bash Grep Glob Agent WebSearch WebFetch mcp__gitlab__*
---

# Revisão de código

Revisão sênior, **somente leitura**, feita por você: captura o diff, roda os testes, percorre o checklist inteiro, pesquisa as dúvidas, valida os achados graves com um validador e entrega o relatório. Se não sobrar nenhum achado, um agent faz uma segunda passada com olhar novo. Não há níveis: toda revisão é completa.

## Arquivos

| Arquivo | Para quê |
|---|---|
| `references/fluxo.md` | passos, filtros, ranking, regras rígidas — leia primeiro |
| `references/checklist.md` | o que verificar no diff, severidade e formato do achado |
| `references/gates.md` | gates do código e o que está fora do escopo (commit, branch, MR) |
| `references/saida.md` | formato do relatório (só achados, em bloco markdown) |
| `references/validador.md` | instrução do validador |
| `references/segunda-passada.md` | instrução do agent que procura de novo quando não houve achado |

## Roteamento

O `args` define o **modo**:

- vazio ou `git` → modo git
- `branch [base]` → modo branch
- SHA/tag (`HEAD~N`, `v1.2.0`) → modo ponto fixo

Ex.: `/revisao`, `/revisao branch main`. Tudo segue `references/fluxo.md`.

## Exemplo

"revisa a branch" → `fluxo.md`: resolve a base, captura `git diff <base>...HEAD`, lê MR e guias, roda testes, percorre `checklist.md`, pesquisa dúvidas, valida `bloqueia`/`importante` com 1 validador, (sobrou zero achado: segunda passada com 1 agent), entrega via `saida.md`.

## Troubleshooting

- Base indeterminável → para e pede `/revisao branch <base>`.
- Achado pré-existente → entra marcado `(já existia)` se é do mesmo assunto ou afeta a mudança; sem relação → descarta.
- Checagem nova → entra na seção certa de `checklist.md` (e em `evals/` se precisar).
