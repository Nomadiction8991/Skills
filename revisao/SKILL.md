---
name: revisao
description: "Sincroniza a cadeia de branches e revisa o código antes do merge. Use para /revisao, review, revisar branch, diff ou commits, conferir o que vai para o MR ou avaliar se pode mergear. Não publica alterações nem cria MRs."
argument-hint: "[git | branch [base] | <sha|tag> | memoria]"
allowed-tools: Read Bash Grep Glob Agent WebSearch WebFetch mcp__gitlab__* mcp__tomticket__ver_chamado
---

# Revisão de código

**Um pedido de revisão executa uma única etapa. Pare após entregar o resultado, inclusive se estiver limpo.** Só outro pedido explícito de revisão permite abrir a próxima rodada. “Pode arrumar”, uma correção, testes concluídos ou o retorno de um agente não são pedidos de revisão.

- Contexto inicial ou repetido com achados → zero agentes. O coordenador consulta chamado e MR, testa, revisa e valida pessoalmente.
- Independente, adversarial ou Claude → no máximo um revisor da etapa salva por pedido. Sem auxiliares, delegação aninhada ou substitutos. Se o revisor nativo devolver uma análise parcial, continue com o mesmo agente neste pedido conforme `references/ciclo.md`. A próxima etapa fica para outra chamada.

Quando o usuário confirmar uma separação após a revisão, registre-a conforme `references/memoria.md` sem abrir outra rodada.

Para `/revisao memoria` siga apenas `references/memoria.md` para consultar ou administrar o histórico. Em cada novo pedido de revisão, execute primeiro o passo 0 de `references/fluxo.md` conforme `references/sincronizacao.md`. Faça fetch com prune, atualize a principal e a cadeia até a branch atual e limpe branches locais integradas. Se o pai foi integrado, atualize a filha sobre a principal e limpe a branch, worktree e containers exclusivos do pai conforme `references/sincronizacao.md`. Se a filha atual divergir da remota, siga `references/wip.md` para integrar e retirar os commits temporários antes da análise. Use a memória do projeto no passo 2. Se existir `graphify-out/`, consulte o Graphify conforme `references/graphify.md` antes de ler muitos arquivos. Use o modelo e o esforço da sessão. Só a etapa final tem configuração própria, Claude Opus 5.6 com esforço `low` via Orca.

| Pedido | Escopo |
|---|---|
| `/revisao`, `branch` ou revisão sem recorte | `auto` — pai imediato, commits da filha, stage, alterações locais e arquivos novos |
| `branch <base>` | `auto` com pai explícito |
| `git` ou apenas mudanças locais | `git` — stage, alterações locais e novos |
| Apenas commits da branch | `branch` — do ancestral comum até HEAD |
| SHA, tag ou `HEAD~N` | `ponto` — comparação desse ponto com HEAD |

**A etapa vem de `ciclo.py abrir` em cada pedido.** Se retornar `independente`, prepare o pedido do agente novo mesmo que a conversa anterior sugira refazer o contexto. Se a etapa anterior ficou incompleta, siga a recuperação de `references/ciclo.md`. Perguntas sobre o resultado ou o andamento não iniciam uma revisão.

**O agente da sessão principal escreve a resposta.** Mesmo ao retomar por evento do Orca, valide o retorno nos passos 6–9 e releia `references/saida.md` no passo 10. Entregue um único bloco Markdown, sem texto antes ou depois.

Leia apenas as referências da etapa ativa. Deixe `orca.md` para quando precisar do Orca, `validador.md` para achados graves e `saida.md` para a entrega. Só o coordenador controla `references/ciclo.md`. Retome a etapa salva. Aplique o escopo de `references/checklist.md` também às pendências e aos retornos dos revisores. Até a separação, relate problemas anteriores ligados ao fluxo. Depois de confirmar o destino em `references/memoria.md`, retire a mesma causa das outras entregas, salvo impacto novo ou requisito próprio. Qualquer achado confirmado, mesmo menor ou já comentado, encerra a rodada. Não antecipe chamadas. Só envie ao Claude a mesma versão que saiu limpa da revisão adversarial. Se a etapa sair limpa, registre o resultado e informe a próxima etapa sem executá-la.

No passo 4, siga `references/testes.md` para selecionar ou reutilizar testes por impacto. Na etapa Claude, se a suíte completa já passou na mesma versão e ambiente, reutilize a aprovação e siga para o Orca sem pedir confirmação nem repetir testes. Se precisar executar e o ambiente estiver desligado, o coordenador sobe o ambiente isolado do worktree por conta própria (normalmente `make up`), testa e restaura o estado inicial conforme essa referência. A cada etapa, revise um fluxo por vez com `references/roteiro.md`. Antes de encerrar, confira se as evidências respondem às perguntas de `references/lote.md`. Antes de declarar a etapa limpa, confirme a cobertura com `limpo --cobertura-completa <etapa>` e confira o recibo. Uma revisão parcial nunca equivale a uma rodada limpa.
