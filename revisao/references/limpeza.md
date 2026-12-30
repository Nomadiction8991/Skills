# Limpar o que já foi integrado

Só o coordenador, no passo 0, depois do fetch e com a branch atual atualizada e conferida. O pedido de revisão autoriza limpar **por completo** toda branch com integração provada: branch, worktree, terminais, containers, volumes e arquivos locais dela. Se o fetch falhou, houve conflito ou alguma restauração ficou pendente, não limpe nada. A limpeza nunca impede a revisão.

## 1. Candidatas

O pai integrado da branch atual e as demais branches locais com MR mergeada ou remota removida.

Fora: a principal, a atual, o pai em uso, a base de comparação, as protegidas, as nunca publicadas e as que têm revisão em andamento. Se ela tem filha, primeiro passe a filha para o pai seguinte, em `branch.<filha>.base` e no Orca. Limpe só quando a filha não precisar mais da ponta antiga. A filha sem isso resolvido segura a limpeza.

## 2. Provar

- **Integrada:** `git merge-base --is-ancestor refs/heads/<nome> refs/remotes/<remoto>/<destino>`, com o destino real da MR. Em squash ou histórico reescrito, exija MR mergeada **e** patches equivalentes na ponta local inteira. Remota ausente ou `gone` não prova nada.
- **Pasta certa:** não é a worktree atual nem a principal.
- **Containers e volumes exclusivos:** nome do projeto Compose, caminhos e montagens pertencem só àquela worktree. Duas worktrees com o mesmo nome de projeto Compose compartilham containers: não derrube.

**Não impedem a limpeza:** terminal aberto, sessão de agente parada, `.env`, banco local, uploads, dependências, build, cache, logs e outros arquivos ignorados pelo Git.

**Impedem, porque a integração não cobre:**

- Código sem commit ou arquivo novo não ignorado, cujo conteúdo não está no destino. Compare com o destino antes: igual ou gerado pode ir. Diferente: preserve e liste os arquivos no aviso.
- Agente trabalhando nela agora.

## 3. Limpar, um item por vez

Confira de novo SHA e estado logo antes. Mudou: refaça as provas.

1. **Containers:** dentro da worktree, `make down`, depois de ler o alvo. Ele não pode atingir outros projetos.
   - Sem `make down` utilizável, descubra o equivalente nos outros alvos, guias e scripts.
   - Depois, apague o que sobrou dela com `docker compose -p <projeto> down --volumes --remove-orphans --rmi local`, usando o arquivo certo. Volume `external`, montado por outro container ou de outro projeto não sai: nesse caso, rode sem `--volumes` e remova só os exclusivos, pelo nome. Nunca use `prune`.
   - Sem Compose, remova só os containers provados, pelo nome.
   - Confira que saíram e que os das outras worktrees continuam ativos.
2. **Worktree e terminais:** no Orca, `orca worktree rm --worktree branch:<nome> --delete-branch --json`. Ele encerra os terminais da pasta. Git puro: `git worktree remove <caminho>`.
   - Recusou só por terminal que não confirmou a saída, ou por arquivo já provado como descartável: repita com `--force`. Por qualquer outro motivo, preserve.
3. **Branch**, se ainda existir: `git branch -d -- <nome>`. Se o Git recusar por squash já provado, use `-D`.
4. **Restos:** confira que a pasta sumiu e rode `git worktree prune`. Pasta que sobrou só com arquivos ignorados: apague esse caminho exato, depois de confirmar que não é link nem contém outra worktree. Remova `branch.<nome>` da configuração, se restar.

Falhou: preserve o que restou, siga e diga o motivo. Nunca apague branch no servidor nem recurso compartilhado. A página dela no ai-memory vence sozinha.

Avise em uma frase o que saiu, com o SHA curto da branch. Para recuperar o código: `git branch <nome> <sha>`. Banco e arquivos locais não voltam.
