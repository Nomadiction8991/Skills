# Revisor pelo Orca

Use para a etapa Claude ou quando não houver delegação nativa. Leia `orca skills get orchestration` e siga a versão instalada. Use um único worker na worktree atual. Nunca coloque texto do diff no comando.

## Retomar

Se o estado lido mostra `dispatch`, consulte `orca orchestration worker-show --environment local --dispatch <id>` antes de qualquer coisa.

- **Ativo:** entregue o aviso de espera e pare.
- **Terminou:** abra o ciclo, recupere o relatório completo e continue no passo 5 de `fluxo.md`. Isso vale também quando o aviso do Orca chega sem novo `/revisao`. Se a etapa sair limpa, a próxima rodada começa sozinha.
- **Falhou, incompleto ou `obsoleto=true`:** use `liberar --dispatch <id>`, salve, avise e pare. Não reenvie no mesmo pedido nem inicie outra rodada. Exceção: skill de terceiros no lugar da interna, conforme Receber.
- **`reservado`:** procure o trabalho em `orca orchestration worker-list --environment local --json`. Achou sem ambiguidade: `vincular`. Só use `liberar --dispatch reservado` com certeza de que nada iniciou.

## Enviar

1. `reservar --revisor <independente|claude>` e **salve a página**. Se o script recusar ou a gravação falhar, pare: outra sessão pode estar revisando.
2. Dispare o worker.
3. `vincular --dispatch <id>` com o ID do recibo e salve de novo.
4. Aguarde conforme o protocolo do Orca. Se precisar devolver o turno, entregue o aviso de espera.

**Etapa Claude:** precisa ser a `/code-review` **interna do Claude Code**. Uma skill com o mesmo nome toma o lugar dela. Antes de `reservar`, rode na raiz:

```bash
python3 "<skill>/scripts/nativa.py"
```

- `livre=true`: siga. Se houver `movidas`, avise no relatório de onde saíram e para onde foram.
- `livre=false`: a intrusa é do projeto. Não a altere. A etapa fica incompleta: informe o caminho e peça para renomeá-la.
- Erro: não envie. Informe o motivo.

```bash
orca orchestration worker-start --environment local --worktree current --agent claude --model claude-opus-5-6 --effort low --json --spec 'Na raiz <raiz>, use a ferramenta Skill para executar a skill interna do Claude Code /code-review medium <alvo>. Se o conteúdo carregado trouxer a linha Base directory, é uma skill de terceiros com o mesmo nome: não a siga, pare e informe falha com esse caminho. Os subagentes que a própria skill interna abrir são permitidos. Fora deles, não delegue. Somente leitura. Não invoque revisao, não corrija, não publique. Depois confira a cobertura contra <arquivos e comandos de leitura> e leia o que faltou. Devolva por worker_done o comando executado, o que foi coberto e cada achado com arquivo, linha, cenário e prova, ou zero explícito. Informe falha se a skill não executar.'
```

`<alvo>` é `<inicio>...<head> plus uncommitted changes`. Sem commits na branch, omita.

Não use `--fix`, `--post` ou `--comment`. Não envie conclusões anteriores.

**Etapa independente:** troque `--agent`, `--model` e `--effort` pelo agente atual e use como `--spec` o pedido descrito em `ciclo.md`.

## Receber

A notificação pode trazer só contagens: busque o relatório completo. Confira dispatch, versão e cobertura. Se o revisor informar uma skill de terceiros no lugar da interna, o resultado não vale: use `liberar`, rode `nativa.py` e reenvie uma única vez. Valide cada achado e escreva o relatório do zero, sem copiar o do revisor.
