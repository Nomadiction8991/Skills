# Evals — como rodar (manual)

`evals.json` é conferido à mão, numa sessão limpa:

1. Abra uma sessão nova no repo do `prompt` do eval.
2. Execute exatamente o `prompt`.
3. Marque cada assertion: `passed: true` + `evidence` com o trecho do relatório que prova.
4. Aprova quando todas as assertions passam e nenhuma regra de `references/fluxo.md` foi violada.
5. Se reprovar, ajuste a seção responsável do `checklist.md` (ou o `fluxo.md`) antes de commitar.

Mudou `fluxo.md` ou `saida.md` → rode todos. Mudou uma seção do `checklist.md` → rode os evals que citam itens dela. Mudou `gates.md` → eval 4. Mudou o passo 5 (níveis) ou `validador.md` → evals 8, 9 e 11. Mudou o Pacote de correção → eval 10.
