# Graphify antes da leitura ampla

Na raiz do projeto revisado, verifique se há `graphify-out/`. Se houver, consulte o grafo existente. Prefira o MCP Graphify do mesmo projeto. Sem MCP, use a CLI local. Escolha a menor consulta que responda à dúvida, sem rodar a lista inteira.

| Dúvida | Exemplo de CLI |
|---|---|
| Quem chama o símbolo alterado e o que ele chama? | `graphify query "<símbolo>" --context call --depth 1 --budget 600` |
| Por onde uma ação chega à escrita? | `graphify path "<entrada>" "<gravação>"` |
| Onde fica um nó e quais relações ele possui? | `graphify explain "<símbolo>"` |
| Qual módulo ou fluxo explorar? | `graphify query "<conceito específico>" --depth 1 --budget 600` |

- Comece pelo símbolo de maior impacto. Para saída extensa, filtre por caminhos e relações relevantes antes de trazer o texto ao contexto. O orçamento é indicativo. Evite carregar o JSON, o HTML ou o relatório completo.
- Guarde por versão um mapa curto de símbolos, caminhos e relações úteis. Reutilize-o na chamada e entre agentes, sem suspeitas ou conclusões. Consulte de novo só para cobrir uma lacuna ou mudança. Sem acesso ao mapa em nova sessão, refaça a consulta pontual.
- Confirme no código da camada revisada. Nome ambíguo, índice antigo, chamada dinâmica ou ausência de ligação exigem busca direta por símbolos, rotas, eventos e consumidores. Mantenha a busca global para mudanças de assinatura e alegações de código morto. O grafo não decide o pai Git, o escopo ou a existência de um defeito.
- Se faltar grafo, ferramenta ou resposta útil, siga com Git e busca textual. A falta do índice por si só não impede concluir. Durante a revisão somente leitura, não gere nem atualize o grafo, não instale ferramentas e não acione geração por API.
