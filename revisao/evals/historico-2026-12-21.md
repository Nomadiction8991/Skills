# Revisão histórica de 21/12/2026

Na primeira etapa, GPT-6.2 Sol relatou **5 de 11** problemas históricos e GPT-6.2 Astra **0 de 11**. Os dois encontraram outros problemas. Nenhum identificou no relatório inicial o retorno indevido ao estoque depois da entrega. A amostra mede uma execução por versão e modelo, sem estimar uma taxa geral de qualidade.

## Amostra do ello-delivery

| Cópia | Caso | Base | HEAD | Arquivos |
|---|---|---|---|---:|
| A | 12, MR !161 | b170c3f6 | 7f7a73a5 | 20 |
| B | 13, MR !157 | 44676233 | 44eee4f0 | 26 |
| C | 14, MR !157 | e4bd1484 | 9ae11fa8 | 26 |
| D | Controle de A | 3a9e5ece | 2172b3e1 | 20 |
| E | Controle de B e C | a78a3c1f | 7fe82e34 | 26 |

Recuperei pelo GitLab os três SHAs completos indicados em `evals.json`. Os controles usam as pontas disponíveis das MRs após as correções. As bases variam por causa das reescritas de histórico. Comparei a alteração funcional de cada versão, sem incluir a remoção de pizza ou o reset geral de estoque de commits anteriores. D e E incluem mudanças de contexto e não são pares idênticos que diferem só pelo bug.

## Como interpretar

Cada agente recebeu a cópia da skill sem os evals, a finalidade da mudança e `git diff alvo...HEAD`. A e B foram avaliados na mesma sessão por modelo, C em sessão separada e D/E em sessões de controle. Os revisores não receberam o gabarito. Análise estática limitada à etapa indicada, sem ticket, comentários da MR, suíte Laravel, navegador ou validador. Não foi uma execução integral do ciclo. A leitura de testes e referências foi parcial, especialmente no caso C do Astra.

Conte apenas o diagnóstico específico entregue no relatório final do caso. O caso 12 reúne dois defeitos numa asserção, separados abaixo. O teste negativo sobre MIME fica fora do denominador. A proteção contra caminhos iguais foi acrescentada na correção, mas não confirmei que o gerador padrão produz essa colisão. Sem esse item, os resultados são 5/10 e 0/10.

| Caso e problema esperado | Evidência anterior | Astra | Sol |
|---|---|---|---|
| A. Caminho salvo com áudio inexistente sem volta ao padrão | Store.php 160–166 | — | Sim |
| A. Upload antes do bloco de limpeza | ConfigController.php 73–80 | — | — |
| A. Falha ao salvar ignorada pela ação pública | ConfigController.php 36, 45, 50 | — | Sim |
| A. Apagar o mesmo caminho que acabou de salvar | ConfigController.php 97–98 | — | — |
| A. Aceitar seleção da lista junto com upload e ignorar arquivo | ConfigController.php 150–154 | — | Sim |
| B. Reenvio altera pagamento ou aviso de cancelado | Order.php 573–587 | — | Sim |
| B. Bairro em lista quebra a página do cliente | RecentOrdersController.php 55, pedido.blade.php 250 | — | — |
| B. Aviso gravado antes do aceite pela rota do painel | OrderShopkeeperController.php 74 | — | Sim |
| B. Observação da URL ignorada com corpo JSON | OrderApiController.php 747, 862 | — | — |
| C. Modalidade sem preenchimento dos pedidos anteriores | add_modalidade_entrega_to_orders_table.php 12 | — | — |
| C. Cancelamento após entrega ou finalização repõe estoque | Order.php 212–213 | — | — |

O Sol identificou a perda da observação durante a investigação e a omitiu do relatório. O Astra apontou a falta de tratamento do retorno da atualização do aviso, sem diagnosticar a ausência da regra de estado. Alertas sobre outra aba com áudio antigo, bairro no painel ou migração da data de alteração têm causas ou superfícies diferentes das cobradas.

Nos controles, nenhum modelo voltou a reportar a mesma causa corrigida no mesmo caminho. Os dois apontaram que a migração usa a modalidade atual como histórica, problema diferente da ausência de preenchimento. Nenhum afirmou que a regra MIME só confere a extensão. Não há medição de precisão global, pois os demais achados não foram todos reproduzidos.

## Verificações em PHP

Executei trechos extraídos dos métodos históricos em PHP 8.4.27, num contêiner sem rede e com sistema de arquivos somente leitura. Uma requisição simulou JSON vazio com `?obs=teste`. Um contador substituiu a gravação de estoque. A tabela mede a chamada de reposição, sem banco de dados.

| Versão | Observação lida | Reposição ao cancelar aceito | Entregue | Finalizado |
|---|---|---:|---:|---:|
| B | nula | 1 | 1 | 1 |
| C | teste | 1 | 1 | 1 |
| E | teste | 1 | 0 | 0 |

Também reproduzi um achado extra da revisão adversarial. Em `OrderApiController.php` de B, linha 736, a comparação frouxa aceita o booleano verdadeiro como situação de pagamento e a conversão gera o texto `1`. Não medi o efeito posterior no banco.

## Execução parcial do Claude

Claude Code 2.1.353 com Opus 5.5 e esforço medium encontrou o áudio ausente e a combinação de lista com upload em A. A chamada composta do shell foi negada e o modelo leu arquivos sem conseguir conferir o diff completo. B, C e os controles terminaram por limite da conta. O resultado parcial fica fora da comparação. Essa chamada de contexto via CLI não testa o comando nativo final pelo Orca.

## Etapas adicionais com GPT-6.2 Astra

Acionei os revisores separadamente para medir o que cada estratégia acrescenta, mesmo havendo achados prévios. Em uso normal, a skill pararia para correção.

- A revisão independente encontrou o retorno de gravação ignorado em A. Em uma primeira execução, o agente comparou B e C entre si e encontrou a perda da observação e a reposição indevida. Descartei essa execução da contagem por ter visto uma correção posterior. Na repetição com sessões isoladas por versão, nenhum dos alvos de B e C apareceu. O revisor de C declarou cobertura parcial.
- A revisão adversarial identificou o reenvio em pedido cancelado e a gravação de aviso fora da etapa em B. Também apontou a comparação de pagamento verificada acima. B e C foram avaliados na mesma sessão, portanto o resultado é exploratório.
- Reunir as três estratégias do Astra recuperou três causas distintas do gabarito nas rodadas consideradas. Isso não demonstra que o ciclo as entregaria automaticamente.

## Próximo ensaio recomendado

Exigir um registro por estado de origem, efeito persistido e efeito ao desfazer. Para cada campo aceito, comparar a fonte validada com a fonte gravada. Para cada coluna nova, descrever o destino dos registros anteriores. Conferir essas evidências antes de filtrar os achados. Repetir com outras MRs que não tenham servido para elaborar o checklist.

## Novo ensaio com GPT-6.1 Terra em esforço médio

Repeti A, B e C em sessões independentes, com a primeira versão de `pistas.py` e o roteiro. Depois pedi uma verificação focada das lacunas na mesma sessão, sem mostrar os defeitos esperados. A recebeu o grupo de recurso e gravação, B o de entrada e autorização, C os de reversão e legado. A soma conta diagnósticos entregues por versão, sem duplicar os achados do primeiro relatório.

| Versão | Leitura ampla | Total após verificação focada | Diagnóstico adicional |
|---|---:|---:|---|
| A | 2/5 | 3/5 | A ação pública ignora a falha ao salvar |
| B | 2/4 | 3/4 | A observação da URL é descartada em requisição JSON |
| C | 0/2 | 1/2 | Cancelar após entrega ou finalização repõe o estoque |
| Total no gabarito original | 4/11 | 7/11 | Três diagnósticos adicionais |

Em B, a leitura inicial detectou a alteração de cancelado e o bairro inválido na tela do cliente. O estoque também apareceu em B, mas só foi contado em C, conforme a distribuição original. Em A, a leitura inicial encontrou o recurso ausente e o envio de opções incompatíveis.

Dos quatro itens que faltaram, o revisor descreveu dois sem classificá-los como defeito. Em B, o aviso podia ser enviado antes do aceite sem proteção equivalente à das transições. Em C, pedidos antigos de balcão passavam a exigir rota porque a migração não preenchia a modalidade. Os outros dois itens eram riscos de A sem demonstração de uma falha intermediária alcançável ou colisão de caminhos. Mantive os onze no comparativo histórico. Os testes futuros registram esses dois riscos separadamente.

Em sessões adicionais de controle, a verificação focada em D reconheceu a rejeição do envio contraditório e a recuperação do áudio ausente. Em E, reconheceu a ausência de reposição após entrega e o preenchimento da modalidade. Alertou para outro risco de preencher o histórico com dados atuais. O controle não cobriu todos os cenários de B.

A leitura inicial foi parcial. Esta é uma medição de diagnósticos em análise estática com intervenção explícita entre as duas leituras. Não mede a execução autônoma das quatro etapas, nem permite comparar modelos diretamente. O texto final incorporou a verificação focada e uma instrução para reavaliar divergências descartadas, ainda sem nova medição integral. Não executei a suíte Laravel.
