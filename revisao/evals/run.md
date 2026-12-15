# Evals — como rodar (manual)

`evals.json` é conferido à mão, numa sessão limpa:

1. Abra uma sessão nova no repo do `prompt` do eval.
2. Execute exatamente o `prompt`.
3. Marque cada assertion: `passed: true` + `evidence` com o trecho do relatório que prova.
4. Aprova quando todas as assertions passam e nenhuma regra de `references/fluxo.md` foi violada.
5. Se reprovar, ajuste a seção responsável do `checklist.md` (ou o `fluxo.md`) antes de commitar.

Mudou `fluxo.md` ou `saida.md` → rode todos. Mudou uma seção do `checklist.md` → rode os evals que citam itens dela. Mudou `gates.md` → eval 4. Mudou o passo 6 ou `validador.md` → evals 8 e 10. Mudou o passo 9 ou `segunda-passada.md` → evals 8, 10 e 11. Eval 9 confere que a saída não volta a ter pacote de correção (roda junto com `saida.md`). Mudou item do `checklist.md` que veio de achado real → rode o eval daquele achado (12 a 14). Mudou a captura do modo git ou a regra de arquivo novo (`fluxo.md`, `checklist.md`, `validador.md`) → eval 15.

Evals com `setup`: faça o que ele pede (clonar, checkout) antes de abrir a sessão. A revisão nunca faz checkout sozinha.
