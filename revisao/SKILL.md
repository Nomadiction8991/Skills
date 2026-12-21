---
name: revisao
description: "Revisão de código somente leitura antes do merge. Use para /revisao, review, revisar branch, diff ou commits, conferir o que vai para o MR ou avaliar se pode mergear. Não cria commits ou MRs."
argument-hint: "[git | branch [base] | <sha|tag> | memoria]"
allowed-tools: Read Bash Grep Glob Agent WebSearch WebFetch mcp__gitlab__*
---

# Revisão de código

Para `/revisao memoria` siga apenas `references/memoria.md` para consultar ou administrar o histórico. Para revisão, comece por `references/fluxo.md` e use a memória do projeto no passo 2. Se existir `graphify-out/`, consulte o Graphify conforme `references/graphify.md` antes de ler muitos arquivos. Use o modelo e o esforço da sessão. Só a etapa final tem configuração própria, Claude Opus via Orca.

| Pedido | Escopo |
|---|---|
| `/revisao`, `branch` ou revisão sem recorte | `auto` — pai imediato, commits da filha, stage, alterações locais e arquivos novos |
| `branch <base>` | `auto` com pai explícito |
| `git` ou apenas mudanças locais | `git` — stage, alterações locais e novos |
| Apenas commits da branch | `branch` — do ancestral comum até HEAD |
| SHA, tag ou `HEAD~N` | `ponto` — comparação desse ponto com HEAD |

Leia apenas as referências da etapa ativa. Deixe `orca.md` para quando precisar do Orca, `validador.md` para achados graves e `saida.md` para a entrega. Só o coordenador controla `references/ciclo.md`. Retome a etapa salva. Qualquer achado confirmado, mesmo menor ou já comentado, encerra a rodada. Não antecipe chamadas. Só envie ao Claude a mesma versão que saiu limpa da revisão adversarial. Se a cobertura estiver completa e não sobrar achado, avance na mesma chamada.

A cada etapa, revise um fluxo por vez com `references/roteiro.md`. Antes de encerrar, confira se as evidências respondem às perguntas de `references/lote.md`. Uma revisão parcial nunca equivale a uma rodada limpa.
