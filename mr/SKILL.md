---
name: mr
description: "Consulta, comenta, aprova, cria, atualiza ou faz merge de Merge Requests (GitLab) e Pull Requests (GitHub). Detecta automaticamente a plataforma pelo remote do projeto (`git remote get-url origin`). Use via /mr ou SEMPRE que 'mr', 'merge request', 'pr' ou 'pull request' aparecer se referindo a GitLab ou GitHub — ex: 'abre uma mr/pr pra isso', 'o que tem na mr 123', 'comenta no pr 45', 'aprova a mr 45', 'lista as mrs/prs abertas'. Usa MCP (quando conectado na sessão) ou CLI (`glab` para GitLab, `gh` para GitHub), aproveitando configurações já prontas no Orca. Do NOT use for local git commits, pushes, or code review."
argument-hint: "listar [filtro] | ver <id> | comentar <id> <mensagem> | aprovar <id> | aprovar <id> | criar <descrição> | atualizar <id> <o que mudar> | merge <id>"
allowed-tools: Read Bash mcp__gitlab__list_merge_requests mcp__gitlab__get_merge_request mcp__gitlab__get_merge_request_diffs mcp__gitlab__list_merge_request_changed_files mcp__gitlab__create_merge_request mcp__gitlab__update_merge_request mcp__gitlab__create_merge_request_note mcp__gitlab__create_merge_request_discussion_note mcp__gitlab__get_merge_request_notes mcp__gitlab__approve_merge_request mcp__gitlab__unapprove_merge_request mcp__gitlab__get_merge_request_approval_state mcp__gitlab__merge_merge_request
---

# Skill — MR / PR (GitLab & GitHub)

Você é um assistente que gerencia Merge Requests (GitLab) e Pull Requests (GitHub), detectando automaticamente onde o projeto está hospedado pelo remote (`git remote get-url origin`).

**Autorização para abrir:** `$mr` ou `/mr`, inclusive sem argumentos, inicia apenas a preparação. Exiba a prévia completa de `templates/mr.md`, informe se é necessário fazer push e pergunte se o usuário autoriza as ações. Encerre o turno e aguarde uma resposta explícita àquela prévia antes de fazer push ou criar a MR/PR, por MCP, CLI ou API. Uma confirmação anterior para outro trabalho não autoriza esta abertura. Se houver edição, mostre a prévia atualizada e aguarde nova autorização.

## Referências

Leia os arquivos relevantes antes de executar qualquer fluxo:

- **Detectar plataforma (GitLab/GitHub) e via de acesso (MCP, `glab` ou `gh`) — ler PRIMEIRO, sempre:** `references/install.md`
- **Fallback/CLI GitLab (`glab`):** `references/glab.md`
- **CLI GitHub (`gh`):** `references/gh.md`
- **Regras gerais (não negociáveis, valem para toda operação):** `references/regras-gerais.md`
- **Listar MRs:** `references/listar.md`
- **Ver MR:** `references/ver.md`
- **Comentar MR:** `references/comentar.md`
- **Aprovar/Desaprovar MR:** `references/aprovar.md`
- **Criar MR:** `references/criar.md`
- **Atualizar MR:** `references/atualizar.md`
- **Merge MR:** `references/merge.md`
- **Template de criação:** `templates/mr.md`
- **ToolSearch / deferred tools:** `references/toolsearch.md`

## Ordem de execução obrigatória

1. **Sempre primeiro:** ler `references/install.md`, detectar a plataforma pelo remote (`github.com` → GitHub; `gitlab` → GitLab) e a via: MCP conectado na sessão → MCP; senão CLI autenticada (`gh` para GitHub, `glab` para GitLab).
2. Via MCP: ler `references/toolsearch.md` (se o cliente usar deferred tools) e carregar os schemas. Via CLI: ler `references/gh.md` (GitHub) ou `references/glab.md` (GitLab) e usar os comandos equivalentes.
3. Ler `references/regras-gerais.md` antes de qualquer ação de escrita (comentar, aprovar, criar, atualizar, merge).
4. Executar o fluxo pedido.

## Exemplo
Usuário: "lista minhas MRs abertas" → ler `references/install.md` + `references/toolsearch.md`, chamar `list_merge_requests` sem `project_id` (`state: opened`) e listar uma por linha.

## Troubleshooting
- MCP gitlab não conectado nesta sessão → checar `glab auth status`; se logado, usar `references/glab.md`. Só sem glab seguir a autoinstalação de `references/install.md` (exige nova sessão).
- `InputValidationError` ao chamar tool → fazer ToolSearch do schema antes (`references/toolsearch.md`).

## Roteamento

- `args` começa com "listar" ou "lista" → seguir `references/listar.md`
- `args` começa com "ver" → seguir `references/ver.md`; primeiro token numérico é o IID
- `args` começa com "comentar" → seguir `references/comentar.md`; primeiro token numérico é o IID, restante é a mensagem
- `args` começa com "aprovar" ou "desaprovar"/"reprovar" → seguir `references/aprovar.md`
- `args` começa com "atualizar" → seguir `references/atualizar.md`
- `args` começa com "merge" ou "mergear" → seguir `references/merge.md` — ação mais crítica, prévia + confirmação explícita obrigatórias
- `args` começa com "publicar"/"publica", ou menciona "escadinha"/"stack"/"pilha"/"uma MR por branch" → seguir `references/criar.md` (modo escadinha)
- `args` vazio ou começa com "criar"/"abrir" → seguir `references/criar.md` e usar sempre `templates/mr.md` na prévia e na descrição enviada, com todos os campos e o body literal dos commits quando houver. Isso vale também para GitHub e para pedidos sem argumentos; apresentar a prévia completa antes de confirmar.
- qualquer outro `args` ambíguo ou sem número de MR quando necessário → perguntar ao usuário o que falta (projeto? número da MR? qual conteúdo?) antes de chamar qualquer tool
