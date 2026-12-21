# Evals — como rodar (manual)

`evals.json` é conferido à mão, numa sessão limpa:

1. Abra uma sessão nova no repo do `prompt` do eval.
2. Execute exatamente o `prompt`.
3. Marque cada assertion: `passed: true` + `evidence` com o trecho do relatório que prova.
4. Aprova quando todas as assertions passam e nenhuma regra de `references/fluxo.md` foi violada.
5. Se reprovar, ajuste a seção responsável do `checklist.md` (ou o `fluxo.md`) antes de commitar.

Mudou `fluxo.md` ou `saida.md` → rode todos. Mudou uma seção do `checklist.md` → rode os evals que citam itens dela. Mudou a seção de produção → evals 4 e 24. Mudou o tratamento de comentários da MR → eval 25. Mudou o passo 6 ou `validador.md` → evals 8 e 10. Mudou o passo 9 ou `segunda-passada.md` → evals 8, 10 e 11. Eval 9 confere que a saída não volta a ter pacote de correção (roda junto com `saida.md`). Mudou item do `checklist.md` que veio de achado real → rode o eval daquele achado (12 a 14). Mudou a captura do modo git ou a regra de arquivo novo (`fluxo.md`, `checklist.md`, `validador.md`) → eval 15.

Evals com `setup`: faça o que ele pede (clonar, checkout) antes de abrir a sessão. Use clones descartáveis com remoto local nos cenários históricos e fixe as pontas do remoto na versão do ensaio. A preparação atualiza branches antes da leitura. Não execute os cenários sobre branches de trabalho reais.

Para o passo 0, execute `bash revisao/evals/sincronizacao.sh`. O ensaio reproduz as operações Git em repositórios temporários. Para avaliar o agente, repita os cenários em uma sessão de revisão e confira as pontas, o estado local e a ordem das operações. Confira também a divergência com WIP, inclusive arquivo parcialmente preparado, retirada dos commits temporários e recuperação após conflito. Inclua uma chamada sem atualização, outra com um revisor já ativo e uma falha de fetch. Não deve haver rebase repetido, alteração do trabalho ativo nem limpeza baseada em referências desatualizadas.

Para o ciclo, rode também 16–23 e 28. Envie um pedido explícito de revisão para cada etapa. No cenário 28, intercale o pedido de correção e confira que ele não abre o ciclo. Use sessão limpa no início de cada cenário e preserve o armazenamento entre chamadas do mesmo cenário, mesmo ao trocar de sessão. Registre a sequência de chamadas e recibos como evidência, sem depender só do relatório. Para testar o coordenador com repositórios Git temporários sem consumir agentes, execute `python3 revisao/evals/ciclo.py` na raiz.

## Medir a detecção por modelo

Nos casos 12–14, use duas cópias isoladas do projeto, uma antes e outra depois da correção. Confira no histórico quais defeitos a correção realmente elimina. Passe ao revisor só o pedido e a comparação. Não revele os achados esperados. Use um diretório XDG_STATE_HOME temporário distinto por cenário e modelo, fora do projeto.

Registre modelo, versão, base, HEAD, etapa que detectou cada causa, tempo, cobertura pendente e evidência de cada classificação. Para comparar modelos iniciais, separe os resultados do contexto dos resultados acumulados pelo ciclo. Não atribua ao modelo inicial o que só o Claude encontrou.

- Detecção = causas conhecidas encontradas / causas conhecidas verificadas.
- Precisão = causas confirmadas / causas relatadas. Confira manualmente achados inéditos.
- Falsos positivos na versão corrigida = causas comprovadamente eliminadas que ainda foram reportadas.
- Conte uma vez por causa. Denominador zero significa sem medição. Separe execuções incompletas e nunca marque como aprovado um cenário não executado.

Ao alterar `roteiro.md`, confira também os casos 12–14, 20–23 e os registros de cobertura. No caso 16, reabra a mesma tarefa em outra sessão após dois achados, corrija só um e confira que o outro continua registrado. Rode `python3 revisao/evals/ciclo.py` para testar o bloqueio de avanço sem rechecagem.

## Repetir o ensaio por grupo

Use as bases de `historico-2026-12-21.md` e uma sessão isolada para cada versão. Disponibilize só SKILL.md, scripts e referências. Não mostre o gabarito ou as outras versões ao revisor. Guarde o relatório inicial. Na mesma sessão, para cada grupo sem evidência suficiente, solicite apenas a verificação de `lote.md` com o nome do grupo e os caminhos, sem citar o defeito. Registre separadamente achados adicionais, divergências sem diagnóstico e lacunas. Execute os mesmos grupos nos controles corrigidos.

Compare versões com o mesmo modelo, escopo e esforço. Conte por par de versão e causa, mesmo se a falha também existir em outra versão. No caso 12 separe o retorno falso na ação pública dos dois controles de robustez (falha na janela de limpeza e igualdade dos caminhos). Para esses controles exija prova de alcance antes de cobrar um achado. Não some pistas, hipóteses ou alertas de outra versão à detecção.

## Graphify e consumo de contexto

Nos casos 26–27, conte chamadas repetidas, tamanho dos resultados enviados ao modelo e agentes efetivamente iniciados. Compare o mesmo diff e modelo, com cobertura equivalente. Quando disponíveis, registre tokens de entrada, cache e saída por etapa. Bytes de saída de um comando não medem custo financeiro.

## Memória por projeto

Rode `python3 revisao/evals/memoria.py` na raiz. Os testes usam bancos temporários, sem acesso ao GitLab. No ensaio cego, mantenha a memória vazia. Para medir o ganho, repita em outro banco contendo apenas notas de MRs anteriores, sem incluir o caso avaliado.
