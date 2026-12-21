# Divergência da branch atual com a remota

Use no passo 0 de `sincronizacao.md`, apenas na filha atual com divergência real. A divergência por si só não exige que o usuário escolha um lado. O objetivo é integrar as duas histórias, preservar as edições e continuar a revisão na mesma chamada. Nunca faça push.

## Definir a base de integração

1. Guarde os SHAs da ponta local **antes do WIP**, da remota após o fetch e do pai atualizado. Confira `git log --left-right --cherry-mark --oneline <remota>...<local>`, o reflog, o destino da MR e `git range-diff` entre as séries da filha. Identifique commits equivalentes, exclusivos e versões diferentes da mesma mudança. Use a ponta remota anterior ao fetch como pista, nunca como limite sem verificar.
2. Se a divergência já resulta de um rebase local equivalente e a remota não traz novidade, preserve a série local e siga a atualização normal do pai. Caso contrário, use como destino a ponta remota da filha já atualizada sobre o pai. Se ela ainda precisar de rebase sobre o pai, prepare essa série em worktree temporário com HEAD destacado conforme as regras de limites de `sincronizacao.md`. Guarde o resultado em referência temporária. Não mova a referência remota.
3. Determine o limite inferior da série local a reaplicar. Em história linear, use o ancestral comum confirmado. Após reescrita remota, exclua do intervalo os commits antigos da principal e do pai. Não descarte uma mudança só por ter título parecido. Se não houver limite confiável, preserve o estado e explique qual ligação ficou ambígua.

## Preservar as edições

Com o worktree limpo, pule os WIPs. Com edições, use este procedimento **em vez do stash**. Registre status, diferenças do índice e do disco, caminhos novos e conteúdos necessários para conferência. Proteja as pontas originais e os WIPs com referências únicas em `refs/revisao/<id>/`. Use um identificador novo por execução.

- Inspecione caminhos, arquivos novos, exclusões e conteúdo antes de preparar. Não grave segredos, arquivos ignorados ou dados privados em commits. Se não puder representar as camadas com segurança, preserve o estado. Não interfira em edições concorrentes, submódulos sujos ou operações Git em curso.
- Se o índice tiver mudanças, crie `git commit -m "WIP revisao <id> stage"` somente com o índice original. Confira a árvore resultante.
- Se restarem edições ou novos, prepare apenas os caminhos conferidos com `git add -A -- <caminhos>` e crie `git commit -m "WIP revisao <id> local"`. Inclua as exclusões. Nunca pule hooks. Confirme os pais, as árvores, os identificadores e o worktree limpo antes de prosseguir. Se um commit falhar, confira o que mudou, desfaça apenas a preparação temporária e os WIPs próprios, preservando o índice original e o disco.

## Reaplicar e resolver

Execute `git rebase --no-update-refs --no-autostash --empty=keep --onto <destino> <limite-local>` na filha. Preserve merges relevantes. Confira também os commits que o Git informou ter omitido. Só aceite equivalência comprovada.

Em conflito, examine a base, as duas alterações, os consumidores e os testes. Resolva apenas quando houver uma combinação demonstrável que preserve as intenções compatíveis. Confira o resultado, prepare apenas os caminhos resolvidos e use `git rebase --continue`. Não escolha um lado inteiro, não use `--skip` por conveniência e não faça correções alheias à integração. Verifique também incompatibilidades sem conflito textual.

Se restar uma decisão de produto ou infraestrutura (por exemplo, se Redis deve existir no deploy), procure a regra no pedido, na MR e nos guias. Sem evidência suficiente, aborte somente o rebase iniciado pela revisão, restaure as camadas originais e pergunte apenas pela decisão concreta. Informe a recuperação se algum passo falhar. Não force a publicação de nenhuma versão.

## Retirar apenas os WIPs

Antes dos testes, tanto após sucesso quanto após aborto, identifique os WIPs desta execução na ponta pelo identificador completo, ordem, pais e patches. Os SHAs mudam no rebase. Confira as omissões e identifique a ponta real anterior à sequência temporária. Se a sequência for inesperada, preserve as referências e não faça reset por contagem.

1. Se o WIP `local` estiver na ponta, use `git reset --mixed <sha-do-pai-desse-WIP>`. O disco mantém as edições e os arquivos novos voltam a ficar fora do índice.
2. Se o WIP `stage` estiver agora na ponta, use `git reset --soft <sha-do-pai-desse-WIP>`. O índice mantém o que estava preparado. Pule a operação da camada ausente. Nunca use `--hard` ou remova um commit real.
3. Confira a branch, o HEAD real, `git diff --cached`, `git diff`, arquivos novos e os commits exclusivos dos dois lados. Compare com as camadas salvas, inclusive quando o mesmo arquivo estava nas duas. Após aborto, exija o estado inicial. Após sucesso, confirme a integração da remota, o pai atualizado e a ausência dos WIPs no intervalo da revisão. Só então remova as referências temporárias próprias pelos SHAs esperados, recapture o escopo e siga a revisão.
