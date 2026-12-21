# Revisão adversarial por cenários

Somente leitura. Não altere dados, não execute requisições reais, testes ou outros agentes. Leia `roteiro.md`, `cobertura.md` e o formato interno de `checklist.md`. Não chame a revisão de novo.

Para cada fluxo alterado, formule uma propriedade observável que deve se manter. Ao desfazer uma operação, verifique primeiro se ainda cabe devolver algo em cada origem. Depois verifique se repetir a ação duplica o efeito. Tente derrubá-la no papel com os caminhos reais do código.

- Intercale duas operações sobre o mesmo registro. Identifique a ordem das leituras, gravações, locks e confirmação. Refaça com mensagem duplicada ou fora de ordem.
- Interrompa antes e depois de cada efeito externo. Simule sucesso com resposta perdida, retomada, falha de limpeza e cancelamento. Confira o saldo final e se a nova tentativa repete o efeito.
- Combine versão antiga e nova de dados, fila, cliente e configuração. Compare ausente, vazio, zero e valores limite. Verifique escopo do dono e transições por caminhos alternativos.
- Para alterações sem estado, procure contradições entre instruções, contratos, exemplos e comportamento. Teste mentalmente uma entrada válida e uma inválida.

Escolha só cenários aplicáveis. Para cada suspeita encontre a proteção que poderia impedir o erro e confira se realmente atua naquele caminho. Devolva cobertura, cenário mínimo, estado esperado e observado por leitura, e evidência. Distinga simulação de teste executado. Descarte hipótese sem caminho reproduzível.
