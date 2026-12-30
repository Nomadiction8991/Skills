# Como revisar

Para quem analisa o código, seja o coordenador ou o agente independente. Somente leitura. O agente independente não roda testes, não altera dados, não chama outros agentes nem o ciclo.

Leia `checklist.md`, `lote.md` e os guias recebidos. Para navegar, use `navegacao.md`. Se não recebeu as pistas, rode na raiz `python3 "<skill>/scripts/pistas.py" --base "<pai>"`. As pistas são um índice de busca textual: confira também os arquivos sem pista.

## 1. Comece pelo contrato

Antes de ler a implementação, use o pedido, os testes anteriores e os consumidores para anotar o que precisa acontecer e o que precisa continuar funcionando. Faça a verificação de coesão do checklist.

## 2. Percorra um fluxo por vez

Priorize o que grava dados ou causa efeito externo. Depois leitores e telas. Para cada fluxo:

1. Leia todo o trecho alterado, a função inteira em volta, as guardas, os chamadores e o método irmão. Arquivo novo é lido inteiro. Se houver dependência implícita, leia o arquivo todo.
2. Compare antes e depois: o que entrava, o que entra, o que é gravado e o que chega ao usuário. Parta também da saída (tela, resposta, evento) e volte até a origem.
3. Responda às perguntas de `lote.md` que se aplicam. "O cancelamento repõe o estoque" não é resposta: mostre o saldo em cada estado de origem.

## 3. Tente quebrar

Para cada fluxo, escolha os cenários aplicáveis e siga o caminho real do código:

- Repetir a ação, desfazer, desfazer duas vezes.
- Duas operações ao mesmo tempo no mesmo registro. Mensagem duplicada ou fora de ordem.
- Falha antes e depois de cada efeito externo. Sucesso com resposta perdida e nova tentativa.
- Dado antigo com código novo. Ausente, vazio, zero e limite.
- Entrada direta pela rota, sem passar pela tela. Usuário ou loja errados.
- Mudança sem estado, como texto, configuração ou contrato: contradição entre instrução, exemplo e comportamento.

Para cada suspeita, procure a proteção que impediria o erro e confira se ela atua naquele caminho. Sem caminho reproduzível, não é achado. Diferença não é defeito por si só.

## 4. Feche a cobertura

Marque os trechos lidos e os que faltam. Continue até acabar a lista, mesmo depois do primeiro problema. Não pare para pedir instruções. Só devolva cobertura parcial diante de um impedimento concreto.

Releia as divergências que você viu e não relatou. Dê destino a cada uma: confirmada, refutada com prova, duplicada, decisão interna ou pendente.

## Retorno do agente

```text
Escopo: <comparação>
Cobertos: <arquivos e trechos> | <entrada → efeito> | <prova>
Pendente: <trechos e motivo, ou nenhum>
Divergências não relatadas: <o quê e por quê>
Achados: <no formato interno de checklist.md, ou zero>
```
