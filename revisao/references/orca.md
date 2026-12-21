# Coordenação pelo Orca

Leia `orca skills get orchestration` e siga o protocolo da versão instalada. Confirme que o worktree atual do Orca é o do passo 1. Use um único worker novo, sem criar branch ou worktree. Substitua os campos na especificação de uma linha, escapando aspas simples conforme o guia. Nunca interpole código do diff no shell.

## Reserva e retomada

- Se já há dispatch, consulte-o antes de disparar outro. Para `reservado`, procure o recibo e confira `orca orchestration worker-list --environment local --json`. Se o recibo identificar inequivocamente o trabalho desta reserva, vincule o ID. Se houver dúvida, mantenha pendente.
- Antes de worker-start execute `reservar --revisor <etapa>` de `ciclo.md`, usando `independente`, `adversarial` ou `claude` conforme o trabalho a enviar. Se o script recusar, pare sem disparar o worker. Só o coordenador que conseguiu a reserva pode iniciar. Após o recibo, execute `vincular --dispatch <id>` com o token da reserva. Preserve o novo token. Se o envio falhar, só use `liberar --dispatch reservado` após confirmar que nenhum worker iniciou.
- Ao retomar um worker ativo, aguarde. Com falha terminal, cobertura incompleta ou resultado obsoleto, use `liberar --dispatch <id>` depois que ele terminar. Pare como pendente. Nunca aprove resultado com `obsoleto=true`. Para sucesso use diretamente achado ou limpo com o ID, sem liberar antes.
- Nas etapas intermediárias sem delegação nativa, substitua no comando abaixo `--agent claude --model claude-opus-5-6 --effort low` por `--agent <id-do-agente-atual>` e **toda** a especificação pelo pedido de `ciclo.md` para aquela etapa, com retorno por worker_done. Use apenas agente disponível e identificado.

## Etapa final

Se o plano da etapa Claude retornar `reutilizar` com `testes.tipo=completa` e `testes.resultado=passou`, use o token desse plano para reservar o Opus na mesma chamada. Não peça nova autorização, não suba o ambiente, não repita testes nem registre outro `passou`. Uma aprovação apenas direcionada não basta.

Use o comando abaixo somente após `reservar --revisor claude` bem-sucedido, com a mesma versão aprovada pelo adversarial e sem achados. Na retomada de um envio ativo, consulte o resultado sem executar o comando novamente.

```bash
orca orchestration worker-start --environment local --worktree current --agent claude --model claude-opus-5-6 --effort low --json --spec 'Na raiz <raiz>, confira <versão e escopo>. Use a ferramenta Skill do Claude Code para executar a skill nativa /code-review medium <alvo>. Somente leitura. Não delegue, não invoque revisao, não corrija, não publique comentários. Use <mapa curto de símbolos se disponível> e confira a cobertura contra <lista de arquivos e comandos de leitura>. Complete manualmente trechos omitidos do mesmo escopo. Siga <caminho absoluto>/references/cobertura.md para registrar a cobertura. Devolva por worker_done o comando executado, escopo coberto e cada achado com arquivo, linha, cenário, causa e prova ou ausência explícita de achados. Informe falha se a skill nativa não executar ou faltar cobertura.'
```

- **auto** peça `/code-review medium <inicio>...<head> plus uncommitted changes`. Se não houver diff commitado, use `/code-review medium`. Envie as quatro listas do inventário e exija a conferência de cada camada, inclusive alterações que se anulam.
- **git** omite o alvo (`/code-review medium`). Confira staged, unstaged e novos não ignorados, mesmo quando só há novos.
- **branch/ponto** passa o intervalo resolvido `<base>...<HEAD>` após `medium`. Verifique que o retorno corresponde à comparação pedida. Descarte conclusões sobre mudanças locais fora dela.
- Não envie conclusões anteriores. Não use plugin homônimo, `--fix`, `--post` ou `--comment`. O esforço do worker e o argumento da skill são independentes.
- Guarde o dispatch do recibo e siga `next`. Se o Orca exigir devolver o turno, entregue o aviso de espera de `saida.md` e pare.
- Nova chamada com dispatch pendente → consulte `orca orchestration worker-show --environment local --dispatch <id>` antes de iniciar qualquer trabalho. Se ativo, aguarde sem duplicar. Se já terminou, recupere o resultado. Ignore eventos obsoletos. Em falha siga a recuperação indicada pelo Orca, sem relançar automaticamente. Aplique a regra de pendência de `ciclo.md`.

## Retorno à sessão principal

1. Ao receber um evento de conclusão, reabra o ciclo no mesmo escopo. Se já recuperou o resultado em uma chamada de revisão, use a abertura dessa chamada. Confira o dispatch, a versão, o inventário e os testes registrados. Aceite o resultado uma única vez.
2. Recupere o relatório completo pelo Orca. A notificação pode trazer só contagens. Se faltarem detalhes para validar os pontos ou a cobertura, siga a regra de revisão incompleta. Não conclua pela ausência de bloqueios.
3. O coordenador retoma `fluxo.md` no passo 6 e segue até o 10. Valide inclusive os itens menores do Opus. Guarde internamente as justificativas de descarte. Após registrar o resultado, releia `saida.md` e escreva o relatório da sessão principal do zero, sem reproduzir a notificação ou a resposta do revisor.
