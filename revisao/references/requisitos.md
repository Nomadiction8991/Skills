# Ferramentas obrigatórias

A revisão precisa do **ai-memory** e do **Serena**. Confira antes de qualquer outra coisa, em todo pedido, inclusive em "Onde parou?" e memória, que só precisam do ai-memory. Faltou uma: **pare**. Não atualize a branch, não limpe, não teste, não revise e não use alternativa.

## Verificar

Ferramenta listada não basta: faça uma chamada real de cada uma.

1. **ai-memory:** `memory_recent` com `limit: 1` no projeto revisado. Lista vazia é sucesso. Agente sem MCP pode usar `ai-memory call memory_recent '{"limit":1}'`.
2. **Serena:** `get_current_config`. O projeto ativo precisa ser a raiz desta worktree. Se não for:
   - Se `.serena/` não for versionada nem ignorada, acrescente `.serena/` ao arquivo indicado por `git rev-parse --git-path info/exclude`. Assim ela não entra na revisão nem na entrega.
   - Rode `activate_project` com o caminho absoluto da raiz e confira de novo. Não faça onboarding.

Ferramentas ainda carregando ou adiadas: procure-as pelo mecanismo do agente e tente mais uma vez antes de concluir que faltam.

## Se faltar

Entregue só este bloco, com a parte da ferramenta que faltou e o motivo real: não instalada, sem login ou fora do ar. Não instale por conta própria e nunca peça o token na conversa.

```markdown
Revisão não iniciada — falta <ferramenta>: <motivo>.

Serena (precisa do uv):
  uv tool install -p 3.13 serena-agent
  serena init
  serena setup claude-code
Em outro agente, troque claude-code pelo nome dele (ex.: codex).
Guia: https://github.com/oraios/serena

ai-memory: configure o MCP com o endereço e o token do seu
servidor. No Claude Code:
  claude mcp add ai-memory <endereço> -s user -t http \
    -H "Authorization: Bearer <token>"

Depois abra uma sessão nova e peça /revisao.
```

No Claude dentro do Orca, acrescente que o perfil é separado: antes dos comandos `claude` e `serena setup`, é preciso `export CLAUDE_CONFIG_DIR="<valor atual da variável>"`.

## Se cair no meio

Tente mais uma vez. Continuou fora: pare, entregue `Revisão incompleta` com os achados já validados e o motivo. Sem gravar no ai-memory, a etapa não conta como concluída.

O Serena não cobrir uma linguagem ou um tipo de arquivo não é falta da ferramenta: use busca textual nesses arquivos.
