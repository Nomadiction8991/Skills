# Perguntas por grupo

Responda com valores e linhas, não com resumo. Uma linha por caso distinto: local, entrada, resultado observado por leitura, resultado esperado, prova ou lacuna.

- **Reversão e estado.** Liste os estados de origem que permitem desfazer. Para cada um, simule três unidades e escreva o saldo antes, depois da ação e depois de repetir. Se houve entrega, consumo ou outro efeito externo, encontre a prova de que ele foi revertido antes de repor o saldo. Transição permitida e teste de sucesso não provam compensação correta.
- **Reversão de migração.** Para cada migração alterada, simule aplicar, gravar algo realista, reverter e reaplicar. Recriar a coluna vazia não recupera valores. Registre o dado perdido e a linha. Aviso na MR não preserva dados. Não execute a reversão.
- **Legado.** Para cada coluna nova, escolha dois registros antigos com comportamentos diferentes. Que valor a migração preenche? O que acontece na primeira decisão que usa o campo? Compare com o comportamento anterior e com um registro criado hoje. Diga em que tela ou ação o usuário percebe.
- **Entrada e autorização.** Para cada operação que grava, refaça o envio direto, sem a tela. Compare estados permitidos e bloqueio de concorrência com a operação irmã. Para cada campo opcional, compare valor só na URL, só no corpo, divergente nos dois e na URL com o campo ausente no corpo JSON. Mostre o que passou na validação e o que foi gravado.
- **Recurso e gravação.** Comece pela resposta pública de sucesso e volte até a escrita. Em cada chamada, siga dois retornos: exceção e falha sem exceção. Onde o recurso é criado, qual é a primeira linha protegida pela limpeza e o que pode falhar entre elas? A leitura sobrevive à remoção do recurso? O que ocorre com duas opções incompatíveis juntas?

Mecanismo preventivo sem falha alcançável não é defeito. Comentário que descreve o comportamento atual não prova que o pedido o exige. Diferencie dado desconhecido de dado perdido que ainda poderia ser recuperado.
