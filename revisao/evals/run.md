# Evals — como rodar (manual)

`evals.json` é conferido à mão, numa sessão limpa:

1. Abra uma sessão nova no repo do `prompt` do eval.
2. Execute exatamente o `prompt`.
3. Marque cada assertion: `passed: true` + `evidence` com o trecho do relatório que prova.
4. Aprova quando todas as assertions passam e nenhuma regra de `references/fluxo.md` foi violada.
5. Se reprovar, ajuste o arquivo do agent responsável antes de commitar.

Mudou `fluxo.md`, `saida.md` ou `agents/contrato.md` → rode todos. Mudou um agent → rode os evals que citam checagens dele. Mudou `gates.md` → eval 4.
Mudou `negocio.md` → evals 5 e 6. Mudou `frontend.md` → eval 7.
Mudou o passo 5 de `fluxo.md` (níveis) ou `generalista.md` → evals 8 e 9.
Mudou o Pacote de correção em `saida.md` ou o formato do achado em `contrato.md` → eval 10.
