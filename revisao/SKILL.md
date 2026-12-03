---
name: revisao
description: "Revisa código como revisor sênior antes do merge em modo somente leitura. This skill should be used when the user says 'revisa isso', 'olha o que vai pro MR', 'está pronto pra mergear?', 'revisa a branch', 'revisa esse diff/commit', 'pode revisar', 'review' — mesmo sem /revisao. Be sure to use this skill whenever a diff, branch or commit needs senior review before merge, even if the user doesn't type /revisao or says it in natural language. Do NOT use for committing changes or creating MRs — read-only review."
argument-hint: "[rapida | completa] [git | branch [base] | <sha|tag>]"
allowed-tools: Read Bash Grep Glob Agent WebSearch WebFetch mcp__gitlab__*
---

# Revisão de código

Revisão sênior, **somente leitura**. Você é o orquestrador: captura o diff, roda os testes, escolhe o nível pelo tamanho e risco, lança só os agents daquele nível, pesquisa as dúvidas uma vez, valida cada achado e entrega o relatório.

## Arquivos — quem lê o quê

| Arquivo | Quem lê |
|---|---|
| `references/fluxo.md` | orquestrador — modos, passos, filtros, ranking, regras rígidas |
| `references/motores.md` | orquestrador — CLI, modelo e esforço de cada agent (Orca ou `Agent` tool) |
| `references/gates.md` | orquestrador — tamanho, mistura e descrição da MR |
| `references/saida.md` | orquestrador — formato do relatório |
| `references/agents/contrato.md` | todo agent — entrada, escopo, nota e formato do achado |
| `references/agents/generalista.md` | Generalista — faz tudo sozinho em diff pequeno |
| `references/agents/fiscal.md` | Fiscal (1 ou 2 instâncias) — regras escritas do projeto |
| `references/agents/batedor.md` | Batedor — bugs certos vistos no próprio diff |
| `references/agents/arquiteto.md` | Arquiteto — design, duplicação, assinatura, escopo |
| `references/agents/detetive.md` | Detetive — dados, estado, integrações, segurança, testes |
| `references/agents/analista.md` | Analista — o pedido (MR/ticket/spec) foi entregue? |
| `references/agents/negocio.md` | Negócio — regra de negócio, fiscal, consumidor e mercado, com pesquisa online (só se o diff toca regra) |
| `references/agents/frontend.md` | Frontend — JS assíncrono, tela, acessibilidade (só se o diff toca frontend) |
| `references/agents/perito.md` | Perito — confirma ou descarta os achados de um agent (em lote) |

O orquestrador **não** lê os arquivos dos agents. Cada agent recebe só o caminho de `contrato.md` + o do seu arquivo.

## Roteamento

Primeiro token opcional de **nível**: `rapida`/`rápida` ou `completa` (sem ele, o nível é automático pelo tamanho e risco — `fluxo.md` passo 5). O resto define o **modo**:

- vazio ou `git` → modo git
- `branch [base]` → modo branch
- SHA/tag (`HEAD~N`, `v1.2.0`) → modo ponto fixo

Ex.: `/revisao rapida`, `/revisao completa branch main`. Tudo segue `references/fluxo.md`; só muda a captura do diff e quais agents rodam.

## Exemplo

"revisa a branch" → `fluxo.md`: resolve a base, captura `git diff <base>...HEAD`, roda testes, lança Fiscal×2 + Batedor + Arquiteto + Detetive + Analista (+ Negócio e Frontend quando o diff pede), valida com Perito, entrega via `saida.md`.

## Troubleshooting

- Base indeterminável → para e pede `/revisao branch <base>`.
- Achado fora do diff ou pré-existente → descarta.
- Uma checagem nova → entra só no arquivo do agent dono (e em `evals/` se precisar). Nada de numeração global.
