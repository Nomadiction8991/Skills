---
name: commit
description: "Avalia pendentes, separa em branches/MRs empilhadas e cria commits conventional commits. Use via /commit ou sempre que o usuário falar sobre commit/comitar, separar mudanças em branches, dividir MR, empilhar branches ou 1 branch 1 MR. Do NOT use for creating MRs, reviewing code, or pushing branches."
argument-hint: "[mensagem | separar]"
allowed-tools: Read Bash Grep Glob mcp__ai-memory__memory_read_page mcp__ai-memory__memory_query mcp__ai-memory__memory_recent mcp__ai-memory__memory_write_page mcp__ai-memory__memory_resolve_write_target
---

# Commit + Separação em MRs

Avalia os pendentes, propõe a divisão em branches/MRs empilhadas (1 branch = 1 MR, um commit por parte distinta, cada um com conteúdo bem separado) e cria o commit bem formatado: $ARGUMENTS

Tudo roda na mesma sessão (sem sub-agente separado). A avaliação (2.5) consulta também as branches, worktrees e a memória conforme `references/separacao.md`. A mensagem do Passo 4 usa o diff real; confirmação `[S]/[N]` e `git commit` só acontecem após aprovação explícita.

## Roteamento — leia só o que o argumento pede

- `args` menciona separar/dividir/empilhar, ou diff com frentes distintas → ir direto ao Passo 2.5 de `references/fluxo.md`
- `args` vazio ou instrução sobre a mensagem → fluxo completo (`references/fluxo.md`)
- Projeto Ello (detectado no Passo 0) → mensagem pela variante `references/ello.md`, resto pelo fluxo geral

## Estado Atual do Repositório

- Status Git: !`git status --porcelain`
- Branch atual: !`git branch --show-current`
- Alterações em staging: !`git diff --cached --stat`
- Alterações não em staging: !`git diff --stat`
- Commits recentes: !`git log --oneline -5`

## Exemplo
Usuário alterou 3 arquivos de um fix e pede commit → 1 commit conventional com subject + corpo em linguagem simples.

## Troubleshooting
- Arquivo compartilhado por mais de uma frente ou teste fora da pasta do código → partição cirúrgica (`references/particao-cirurgica.md`) no Passo 2.5.
- Projeto Ello estando na base (main/master) → criar branch antes, nunca commitar direto (no Orca: worktree nova).
- No Orca IDE → nunca `git checkout -b` na worktree atual; cada branch do plano é uma worktree com pai explícito (`references/orca-worktrees.md`).

## Referências

- **Regras gerais (não negociáveis):** `references/regras-gerais.md`
- **Orca IDE, worktrees e containers (cada branch = 1 worktree com pai/filho e container próprio):** `references/orca-worktrees.md`
- **Critérios de separação (o que separa, o que fica junto, procedimento hunk a hunk):** `references/separacao.md`
- **Fluxo do comando (passo a passo, inclui detecção de projeto Ello):** `references/fluxo.md`
- **Partição cirúrgica (staging parcial, arquivos compartilhados, régua estrita e rascunhos):** `references/particao-cirurgica.md`
- **Especificação Conventional Commits:** `references/conventional-commits.md`
- **Variante Ello (projetos do Ello ERP):** `references/ello.md` + `templates/ello-commit.md`
- **Template de mensagem:** `templates/commit.md`
- **Template do plano de MRs (grafo de branches):** `templates/mr-plan.md`
- **Ajuda:** `help.md`
- evals/evals.json — evals (prompt → saída esperada + assertions); `evals/run.md` — como rodar
