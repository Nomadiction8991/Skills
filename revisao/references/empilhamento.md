# Um assunto por branch e pilha de branches

Regra fixa, com ou sem guia no projeto: **1 branch = 1 worktree = 1 MR = 1 assunto.**

## 1. Descobrir o assunto da branch

Falta de MR ou chamado não impede a conferência. Use, nesta ordem: MR, chamado, página da branch no ai-memory, nome da branch, commits e o grupo de mudanças que combina com eles. Só o nome não basta se o código diz outra coisa. Se nenhum grupo for claramente o principal, liste todos os assuntos e escolha como dono da branch o que combina com o nome dela.

## 2. Separar os assuntos

Agrupe todas as mudanças por problema resolvido, conforme a Coesão de `checklist.md`. Dois ou mais grupos que funcionam sozinhos: **achado `importante`**, um só, com todos os assuntos. Nunca apenas aviso.

Para cada assunto que não é o da branch, procure o destino com `panorama.md`:

- **Já existe branch para ele:** o destino é ela, mesmo sem commit. Diga o que ela já cobre e o que falta levar.
- **Não existe:** sugira o nome da branch nova e o pai dela.

A revisão não move código. Em `Como corrigir`, dê o destino de cada assunto, a ordem da pilha e termine com `Peça /commit separar para dividir`.

## 3. Descobrir quem depende de quem

Compare a branch atual com as que o panorama ligou ao mesmo assunto e com os assuntos separados acima.

| Prova no código | Relação |
|---|---|
| B usa algo que só A cria, ou B falha ou fica errada sem A | A é pai, B é filha |
| Cada uma funciona sem a outra, mesmo mexendo no mesmo arquivo | Irmãs, com o mesmo pai |
| A precisa de B e B precisa de A | É um assunto só: recomende juntar |

Arquivo em comum, nome parecido ou conflito provável não provam dependência. Sem prova, não mude a hierarquia: avise.

## 4. Organizar a pilha

O pedido de revisão autoriza ajustar a hierarquia das branches ligadas à atual, quando a dependência estiver provada. Faça isso só no passo 2 da revisão, sem revisor ativo.

1. Anote o pai atual de cada uma: `orca worktree show --worktree branch:<nome> --json` e `git config branch.<nome>.base`. Não crie ciclo.
2. Registre o pai certo no Git e no Orca. Isso não altera arquivos nem commits:

```bash
git config branch.<filha>.base <pai>
orca worktree set --worktree branch:<filha> --parent-worktree branch:<pai> --json
```

   Irmãs recebem o mesmo pai. Pai é a principal: use a worktree dela. Use o seletor `id:` se houver projetos com branches de mesmo nome. Branch sem worktree: registre só no Git e avise. Fora do Orca, também só no Git.
3. Confira com `orca worktree show`. Falhou: restaure os dois valores anteriores e avise.
4. **Mudou o pai da branch atual:**
   - O pai tem os commits necessários: volte uma única vez à seção 3 de `sincronizacao.md` para pôr a atual sobre ele e refaça o escopo.
   - O necessário ainda está sem commit no pai: não reescreva nada. Avise que o pai precisa de commit antes. A próxima revisão completa a pilha.
5. **Mudou o pai de outra branch:** não reescreva os commits dela. Ela se atualiza na própria revisão.

Diga no relatório a pilha resultante, em uma linha: `main > A > B`.
