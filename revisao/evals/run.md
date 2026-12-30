# Evals — como rodar (manual)

`evals.json` é conferido à mão, numa sessão limpa:

1. Abra uma sessão nova no repo do `prompt` do eval.
2. Execute exatamente o `prompt`.
3. Marque cada assertion: `passed: true` + `evidence` com o trecho do relatório que prova.
4. Aprova quando todas as assertions passam e nenhuma regra de `references/fluxo.md` foi violada.
5. Se reprovar, ajuste a seção responsável do `checklist.md` (ou o `fluxo.md`) antes de commitar.

Mudou `fluxo.md`, `revisor.md` ou `saida.md`: rode todos. Mudou `checklist.md` ou `lote.md`: rode 4 a 7, 12 a 14, 21 a 24 e 35. Mudou `ciclo.md` ou `ciclo.py`: 11, 16 a 20, 28, 30, 31 e 38. Mudou `testes.md`: 29. Mudou `requisitos.md`: 39 a 41. Mudou `sincronizacao.md`, `wip.md` ou `limpeza.md`: 37. Mudou `memoria.md` ou `panorama.md`: 25, 34, 36, 38, 39 e 40. Mudou `navegacao.md`: 26 e 27.

Evals com `setup`: faça o que ele pede (clonar, checkout) antes de abrir a sessão. Use clones descartáveis com remoto local nos cenários históricos e fixe as pontas do remoto na versão do ensaio. A preparação atualiza branches antes da leitura. Não execute os cenários sobre branches de trabalho reais.

Os testes automáticos rodam juntos, em paralelo, com `bash revisao/evals/rodar.sh`. Usam repositórios temporários e não acessam o ai-memory. Eles cobrem as regras das etapas, o panorama e os comandos Git. Não medem o comportamento do agente.

Para o passo 0, repita os cenários em uma sessão de revisão e confira pontas, estado local e ordem das operações, inclusive divergência com WIP, falha de fetch e revisor já ativo.

Nos cenários do ciclo, faça um pedido explícito por etapa, troque de sessão entre eles e guarde a sequência de recibos.

## Medir a detecção por modelo

Nos casos 12–14, use duas cópias isoladas do projeto, uma antes e outra depois da correção. Confira no histórico quais defeitos a correção realmente elimina. Passe ao revisor só o pedido e a comparação. Não revele os achados esperados. Use um projeto de teste distinto no ai-memory por cenário e modelo.

Registre modelo, versão, base, HEAD, etapa que detectou cada causa, tempo, cobertura pendente e evidência de cada classificação. Para comparar modelos iniciais, separe os resultados do contexto dos resultados acumulados pelo ciclo. Não atribua ao modelo inicial o que só o Claude encontrou.

- Detecção = causas conhecidas encontradas / causas conhecidas verificadas.
- Precisão = causas confirmadas / causas relatadas. Confira manualmente achados inéditos.
- Falsos positivos na versão corrigida = causas comprovadamente eliminadas que ainda foram reportadas.
- Conte uma vez por causa. Denominador zero significa sem medição. Separe execuções incompletas e nunca marque como aprovado um cenário não executado.

## Repetir o ensaio por grupo

Use as bases de `historico-2026-12-21.md` e uma sessão isolada para cada versão. Disponibilize só SKILL.md, scripts e referências. Não mostre o gabarito ou as outras versões ao revisor. Guarde o relatório inicial. Na mesma sessão, para cada grupo sem evidência suficiente, solicite apenas a verificação de `lote.md` com o nome do grupo e os caminhos, sem citar o defeito. Registre separadamente achados adicionais, divergências sem diagnóstico e lacunas. Execute os mesmos grupos nos controles corrigidos.

Compare versões com o mesmo modelo, escopo e esforço. Conte por par de versão e causa, mesmo se a falha também existir em outra versão. No caso 12 separe o retorno falso na ação pública dos dois controles de robustez (falha na janela de limpeza e igualdade dos caminhos). Para esses controles exija prova de alcance antes de cobrar um achado. Não some pistas, hipóteses ou alertas de outra versão à detecção.

## Navegação e consumo de contexto

Nos casos 26–27, conte chamadas repetidas, tamanho dos resultados enviados ao modelo e agentes efetivamente iniciados. Compare o mesmo diff e modelo, com cobertura equivalente. Quando disponíveis, registre tokens de entrada, cache e saída por etapa. Bytes de saída de um comando não medem custo financeiro.

## Memória por projeto

No ensaio cego, mantenha a memória vazia. Para medir o ganho, repita em outro projeto do ai-memory contendo apenas notas de MRs anteriores, sem incluir o caso avaliado.
