# Limpar o que já foi integrado

Só o coordenador, no passo 0, depois do fetch e com a branch atual atualizada e conferida. O pedido de revisão autoriza limpar o que tiver **todas** as provas abaixo. Na dúvida, preserve e siga: a limpeza nunca impede a revisão. Se o fetch falhou, houve conflito ou alguma restauração ficou pendente, não limpe nada.

## 1. Candidatas

O pai integrado da branch atual e as demais branches locais com MR mergeada ou remota removida.

Fora: a principal, a atual, o pai em uso, a base de comparação, as protegidas, as nunca publicadas e as que ainda têm branch filha ativa ou revisão em andamento.

## 2. Provas

- **Integrada:** `git merge-base --is-ancestor refs/heads/<nome> refs/remotes/<remoto>/<destino>`, com o destino real da MR. Em squash ou histórico reescrito, exija MR mergeada **e** patches equivalentes na ponta local inteira. Remota ausente ou `gone` não prova nada.
- **Worktree livre:** não é a atual, nem a principal, sem edições, arquivos novos, submódulo alterado, operação Git ou agente trabalhando nela.
- **Arquivos ignorados:** dependências, build, cache e logs podem ir. `.env` só se for igual ao de outra worktree ou ao exemplo do projeto. Banco local, upload ou arquivo próprio do usuário: preserve a worktree e avise.
- **Containers exclusivos:** nome do projeto Compose, caminhos e montagens pertencem só àquela worktree. Duas worktrees com o mesmo nome de projeto Compose compartilham containers: não derrube.

## 3. Limpar, um item por vez

Confira de novo SHA e estado logo antes. Mudou: preserve.

1. **Containers:** dentro da worktree da branch, use `make down`.
   - Leia o alvo antes. Se ele apaga volumes ou dados (`-v`, `--volumes`, `prune`, `rm` de dados) ou atinge outros projetos, não use.
   - Sem `make down` utilizável, descubra o equivalente nos outros alvos, guias e scripts, ou use `docker compose down` com o arquivo e o projeto certos, sem `-v`.
   - Sem Compose, pare e remova só os containers provados, pelo nome.
   - Confira que saíram e que os das outras worktrees continuam ativos.
2. **Worktree:** do Orca, pela CLI dele. Git puro, `git worktree remove <caminho>`, sem força.
3. **Branch:** `git branch -d -- <nome>`. Se o Git recusar por squash já provado, guarde a ponta em `refs/limpeza/<nome>` e use `-D`.

Falhou: não force, preserve o que restou e siga. Nunca apague volumes, dados, redes compartilhadas ou branch no servidor. As páginas do ai-memory da branch vencem sozinhas em 90 dias.

Avise em uma frase no relatório o que saiu. Se perguntarem como recuperar: `git branch <nome> <sha>`.
