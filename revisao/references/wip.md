# Branch atual divergente da remota

Use só quando a branch atual e a remota dela têm commits diferentes. Objetivo: juntar as duas histórias sem perder edições. Nunca faça push.

## 1. Entender a divergência

Guarde os SHAs local, remoto e do pai. Compare com `git log --left-right --cherry-mark --oneline <remota>...<local>`, `git range-diff` e o reflog.

- A remota só tem versões antigas dos mesmos commits, por causa de um rebase local: mantenha a local e volte a `sincronizacao.md`.
- A remota tem novidade: o destino é a ponta remota, levada sobre o pai atualizado se preciso. Faça isso em worktree temporária destacada, sem mover a referência remota.
- O limite dos commits locais a reaplicar é o ancestral comum confirmado. Título parecido não prova equivalência. Sem limite confiável, preserve tudo e informe.

## 2. Guardar as edições em commits temporários

Com a pasta limpa, pule. Senão, use isto **no lugar do stash**. Salve antes `git status`, `git diff --cached`, `git diff` e a lista de novos fora do projeto. Guarde a ponta em `refs/revisao/<id>/`.

1. Confira o conteúdo. Não grave segredos nem ignorados. Submódulo sujo: preserve o estado e informe.
2. Se há stage: `git commit -m "WIP revisao <id> stage"`.
3. Se restam edições ou novos: `git add -A -- <caminhos>` e `git commit -m "WIP revisao <id> local"`.

Não pule hooks. Se um commit falhar, desfaça só os WIPs e restaure as camadas.

## 3. Reaplicar

```bash
git rebase --no-update-refs --no-autostash --empty=keep --onto <destino> <limite>
```

Em conflito, leia a base, os dois lados, os consumidores e os testes. Resolva só quando houver uma combinação demonstrável que preserve as duas intenções. Não use `--skip` nem escolha um lado inteiro. Se depender de decisão de produto ou infraestrutura sem resposta no pedido, aborte, restaure e pergunte só isso.

## 4. Retirar os WIPs

Faça antes dos testes, após sucesso ou aborto. Identifique-os pelo nome completo e pela ordem na ponta. Sequência inesperada: não faça reset, preserve e informe.

1. WIP `local` na ponta: `git reset --mixed <pai dele>`.
2. WIP `stage` na ponta: `git reset --soft <pai dele>`.
3. Compare as camadas com o que foi salvo. Confirme que nenhum WIP ficou no histórico e que a remota foi incorporada. Só então apague as referências que você criou.
