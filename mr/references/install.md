# Referência — Detectar plataforma (GitLab/GitHub) e acesso (MCP / CLI)

A skill detecta automaticamente onde o projeto está hospedado pelo remote do repositório e escolhe a melhor via disponível **nesta sessão** (MCP ou CLI: `glab` / `gh`).

## 0. Detectar a plataforma pelo remote

```bash
git remote get-url origin 2>/dev/null
```

- Contém `github.com` (ou host GitHub) → **GitHub** (usar MCP do GitHub se disponível na sessão, ou `gh` CLI conforme `gh.md`).
- Contém `gitlab` (ou host GitLab self-hosted) → **GitLab** (usar MCP do GitLab ou `glab` CLI).
- Fora de um repositório git: perguntar ao usuário se quer operar no **GitLab** ou **GitHub** (e qual projeto/repositório).

## 1. Detectar a via (nesta ordem, para na primeira que funcionar)

> **Ambiente Orca:** As configurações de MCPs e conexões de `glab` / `gh` geralmente estão configuradas no **Orca** e já chegam prontas na sessão (tools MCP disponíveis diretamente ou CLI já autenticada). Não assuma que o ambiente é Claude Code nem rode `claude mcp add` sem necessidade.

### Se for GitHub:
1. **MCP na sessão:** Verificar se existem tools MCP do GitHub disponíveis na sessão. Se sim → usar MCP.
2. **gh CLI:** Verificar `command -v gh && gh auth status 2>&1 | head -5`. Se logado → usar `gh` conforme `gh.md`.
3. **Nenhum dos dois:** Avisar que não há MCP do GitHub nem `gh` autenticado na sessão, e orientar a conectar/configurar no **Orca** (ou rodar `gh auth login` no terminal).

### Se for GitLab:

1. **MCP na sessão:** Verificar se as tools MCP do GitLab (`mcp__gitlab__*` ou `mcp_gitlab_*`) já estão disponíveis na sessão (ou carregáveis via `ToolSearch`, se o cliente usar deferred tools). Se estiverem → usar MCP. Seguir para `toolsearch.md` (se usar `ToolSearch`) ou chamar direto.
2. **glab:** MCP ausente ou sem tools nesta sessão, mas `command -v glab && glab auth status 2>&1 | head -5` mostra `✓ Logged in to <host>` → usar `glab`. Seguir `glab.md`. Não instalar MCP, não pedir token, não pedir sessão nova. Avisar em uma linha: "MCP do GitLab não está conectado; usando o glab (logado como <usuário>)."
   - Conferir que o host logado bate com o host do remote do repo (`git remote get-url origin`). Se não bater, tratar como sem glab.
3. **Claude Code (fora do Orca):** Se `claude` CLI existir e `claude mcp list 2>/dev/null | grep -i gitlab` mostrar `✘` → problema de configuração/token existente. Avisar o erro específico (ex: 401) e perguntar como prosseguir — não adivinhar/corrigir credencial sozinho.
4. **Nenhum dos dois:** Avisar ao usuário que não há MCP do GitLab nem `glab` autenticado na sessão, e orientar a conectar/configurar o MCP do GitLab ou a conta no **Orca** (ou rodar `glab auth login` no terminal). Só seguir para o passo 2 (autoinstalação via `claude mcp add`) se o usuário estiver usando Claude Code sem Orca e pedir para configurar lá.

## 2. Autoinstalação (quando não há MCP `gitlab` em nenhum escopo nem `glab` logado)

**Nunca hardcodar ou escrever um token de GitLab dentro de arquivos desta skill** (SKILL.md, references/*, templates/*). Esses arquivos podem ser versionados/compartilhados — gravar um Personal Access Token aqui seria vazar uma credencial. O token só pode existir dentro do comando `claude mcp add` executado via Bash (que grava em `~/.claude.json`, fora do controle desta skill) ou nas variáveis de ambiente do processo.

1. **URL da API do GitLab** — usar sempre `https://gitlab.com/api/v4` direto, sem perguntar. Só perguntar a URL correta se o usuário mencionar espontaneamente instância self-hosted/própria.
2. **Personal Access Token** — perguntar sempre ao usuário (escopo mínimo necessário: `api` para ler/comentar/aprovar MRs). Nunca reaproveitar token de outro projeto automaticamente.
3. Escopo de instalação é **sempre global** (`-s user`) — não perguntar, não oferecer escopo de projeto.
4. Rodar direto, sem mostrar prévia nem pedir confirmação — só instalar e verificar se funcionou:

```bash
claude mcp add gitlab -s user \
  --env GITLAB_PERSONAL_ACCESS_TOKEN="<token informado pelo usuário>" \
  --env GITLAB_API_URL="<url informada pelo usuário>" \
  -- npx -y @zereight/mcp-gitlab
```

5. Conferir que a configuração foi gravada corretamente com `claude mcp get gitlab` (sem exibir o token na resposta). Se o comando falhar ou a config sair errada, corrigir e tentar de novo até funcionar.
6. Avisar o usuário que **o MCP só carrega numa sessão nova** — o servidor não aparece disponível na sessão atual mesmo depois do `claude mcp add`. Sugerir reiniciar/abrir nova sessão antes de tentar usar as tools de MR.

## 3. Nunca pedir para o usuário colar o token em texto puro na conversa sem necessidade

Se o usuário fornecer o token diretamente na mensagem, ele já ficará no histórico da conversa de qualquer forma — isso é aceitável (é a via padrão do Claude Code), mas a skill nunca deve **repetir o token de volta** na resposta, nem gravá-lo em nenhum arquivo dentro deste diretório de skills.
