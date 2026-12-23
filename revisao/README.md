# /revisao

Revise uma branch antes do merge, incluindo o que ainda está no seu computador. Abra o projeto no agente e digite `/revisao`. Se houver problemas, corrija o código e repita o comando. A skill retoma a etapa que encontrou o problema e confere a mudança inteira de novo.

A preparação atualiza o Git local. A análise seguinte é somente leitura no projeto e nas integrações. Ela pode executar testes em ambiente isolado. Não aplica correções, faz push ou publica comentários na MR.

[Instalação](#instalação) · [Escopo](#escopo) · [Etapas](#etapas) · [Relatório](#relatório) · [Memória](#memória) · [Retomada](#retomada) · [Manutenção](#manutenção)

## Instalação

No terminal, com Git e `npx` disponíveis, instale só esta skill para o seu usuário.

```bash
npx skills add Nomadiction8991/Skills --skill revisao -g
```

Para atualizar apenas a instalação global da `revisao`, execute no terminal.

```bash
npx skills update revisao -g
```

Os comandos com barra deste guia são pedidos ao agente, digitados na conversa do projeto que você quer revisar.

| Recurso | O que precisa estar disponível |
|---|---|
| Comparação e retomada entre sessões | Git, Python 3.9 ou superior com SQLite e armazenamento local fora do projeto |
| Revisores independentes | Delegação com contexto separado no agente atual ou via Orca |
| Etapa final | Orca com acesso ao worktree atual, Claude Code, Opus e a skill nativa `/code-review` |
| Discussões e aprendizado de uma MR | Acesso autenticado de leitura ao GitLab e `origin` identificável |
| Mapa de chamadas, opcional | Pasta `graphify-out/` já existente e Graphify via MCP ou terminal |

## Escopo

| Pedido | O que entra na revisão |
|---|---|
| `/revisao` ou `/revisao branch` | Commits da branch desde a separação do pai, stage, mudanças fora do stage e arquivos novos que o Git não ignora |
| `/revisao branch main` | As mesmas quatro partes, escolhendo `main` como base |
| `/revisao git` | Só mudanças locais, incluindo stage e arquivos novos |
| `/revisao apenas commits da branch` | Só o que foi commitado desde o ancestral comum com o pai |
| `/revisao HEAD~2` | Do ancestral comum com a referência indicada até HEAD, sem mudanças locais. Também aceita SHA ou tag |

### Como a skill escolhe a branch pai

```text
main
├── filho-1
│   └── filho-2
└── filho-3
```

Antes de cada revisão, a skill faz fetch com prune e atualiza a cadeia da branch atual. Em `filho-2`, atualiza `main`, depois `filho-1` e por último `filho-2`. Mesmo com `main` em dia, um avanço de `filho-1` exige atualizar `filho-2`. Em `filho-3`, a ligação é direta com `main`. O rebase pode mudar os identificadores dos commits locais.

A [preparação Git](references/sincronizacao.md) preserva mudanças locais e remove branches locais antigas apenas quando comprova a integração no destino remoto. Quando o pai já foi integrado, a filha é atualizada sobre a principal. Após confirmar o resultado, a revisão limpa a branch pai, sua worktree e os containers exclusivos quando não houver trabalho ou dependências a preservar. Branches em uso ou com commits exclusivos ficam protegidas. Se a filha atual divergir da remota, a revisão tenta integrar os dois históricos com [commits WIP locais](references/wip.md) para as edições pendentes. Retira os WIPs antes de analisar e mantém separado o que estava no stage. Se houver uma decisão sem resposta no pedido ou no código, restaura o trabalho e informa a pendência. Consultas de memória e retornos de agentes não repetem a preparação.

Em `filho-2`, a base esperada é `filho-1`. Se você tiver três commits, três arquivos no stage e doze com mudanças locais, basta pedir `/revisao`. Mesmo quando um arquivo aparece em várias partes, a skill confere cada alteração e o resultado combinado. Em `filho-3`, a base esperada é `main`.

O Git nem sempre registra de qual branch outra nasceu. A skill procura evidências na configuração, na hierarquia do Orca, no histórico local de criação e troca de branches, no upstream e nos commits. Quando necessário, confere o destino da MR aberta. Se a dúvida persistir, pede a base. Na raiz sem pai confirmado, revisa as mudanças locais e avisa da limitação.

A comparação começa no ancestral comum. Assim, commits feitos **só no pai** depois da separação ficam fora da revisão da filha.

## Regras do projeto

A revisão compara o objetivo da MR com as alterações e confere os guias aplicáveis a cada arquivo. No [ello-delivery](references/ello-delivery.md), verifica também os testes em português, as telas, as filas, a integração e a reversão da migração de imagens. Nesse projeto ou quando o guia exigir coesão, indica mudanças independentes que deveriam ficar em outra MR. Os achados confirmados continuam sem limite numérico.

## Etapas

**Cada pedido de revisão executa uma etapa e para.** A primeira usa só a conversa atual. Cada etapa seguinte pode chamar um único revisor. Para avançar, a etapa anterior precisa ter terminado sem achados ou pendências e você precisa pedir outra revisão.

| Ordem | Quem revisa | O que procura |
|---|---|---|
| 1. Contexto | O modelo da conversa atual | Compara o pedido com a implementação, os testes e os fluxos afetados |
| 2. Independente | Um agente novo, sem os veredictos anteriores | Parte de telas, respostas e outros consumidores para descobrir contratos quebrados |
| 3. Adversarial | Outro agente em contexto separado | Examina cenários como repetição, cancelamento, concorrência, falha parcial e dados antigos |
| 4. Claude | Claude Code via Orca, Opus 5.6 com esforço `low` | Executa a skill nativa `/code-review medium` no mesmo escopo e confere trechos omitidos |

As três primeiras etapas usam as escolhas da sessão. Só a última fixa modelo e esforço. Para chegar ao Claude, a versão do código precisa ser a mesma que passou na etapa adversarial.

### Exemplo de uso

| Seu pedido | O que acontece | Novos revisores |
|---|---|---|
| `/revisao` | O contexto encontra uma rota ausente no stage e para. | 0 |
| `Pode arrumar` | O pedido de correção fica fora da skill. A etapa salva permanece a mesma. | 0 pela revisão |
| `/revisao` | O contexto confere a correção e o restante do escopo. A etapa termina limpa. | 0 |
| `/revisao` | O independente revisa e termina sem achados. | 1 |
| `/revisao` | O adversarial verifica cenários de falha e termina sem achados. | 1 |
| `/revisao` | Claude executa a revisão final. Se estiver limpa, o ciclo termina. | 1 |

Se o agente nativo devolver uma análise parcial, o coordenador pede ao mesmo agente que termine os trechos faltantes no mesmo pedido. Se não conseguir continuar, informa o que ficou pendente e o motivo.

Se o independente ou o adversarial encontrar um problema, a próxima revisão repete aquela etapa. Uma alteração depois de uma etapa limpa de contexto ou independente reinicia a análise no contexto. Alterações enquanto a etapa salva é Claude exigem nova revisão adversarial.

Se o próprio Claude encontrar um problema, repetir o comando com o mesmo código reconfere a pendência localmente. Depois de uma mudança no código, a revisão volta à etapa adversarial antes de um novo envio ao Claude.

### Como a skill controla o custo

- O coordenador seleciona os testes por impacto e compartilha o escopo com o revisor da etapa. Os revisores não repetem os testes.
- Com Graphify, a skill consulta o grafo existente e reaproveita um mapa curto de relações. Confere os caminhos no código. Sem grafo, usa Git e busca textual. A revisão não gera nem atualiza o índice.
- O coordenador consulta o chamado e a MR e valida todos os achados no próprio contexto. Essas tarefas não abrem agentes auxiliares.
- Encontrar qualquer problema confirmado, mesmo menor, encerra a rodada. A próxima rodada depende de outro pedido seu.

### Quando a suíte completa roda

| Situação | Testes |
|---|---|
| Mudança localizada ou correção | Grupos afetados, consumidores e casos de regressão |
| Mesma versão e ambiente, com cobertura suficiente | Reutiliza o resultado aprovado |
| Autorização, banco, código compartilhado ou impacto incerto | Suíte completa |
| Quinta versão revisada desde a última aprovação completa | Suíte completa |
| Antes de enviar ao Claude | Reutiliza a aprovação completa da mesma versão e ambiente. Sem aprovação válida, roda a suíte completa. |

O primeiro planejamento conta como uma versão. Repetir o pedido sem mudar o código mantém o contador. Uma suíte completa aprovada em qualquer etapa zera a contagem. Uma falha não zera o contador nem libera o próximo revisor.

Por exemplo, se você revisar quatro versões diferentes e repetir três vezes a revisão da quarta, a contagem continua em quatro. A próxima alteração exige a suíte completa. Se o Claude entrar antes disso, a checagem completa é antecipada.

A seleção usa o grafo e o código. O coordenador verifica o resultado do executor do projeto. Se precisar executar testes, a revisão sobe o ambiente isolado do worktree (geralmente com `make up`) e restaura o estado inicial ao terminar. Usa `make down` quando criou o ambiente inteiro e pode encerrá-lo sem afetar outros serviços ou dados. Se o ambiente continuar indisponível, a etapa fica pendente e os problemas já confirmados ainda podem ser relatados. Consulte as [regras de testes por impacto](references/testes.md).

## Relatório

Mesmo quando o Opus termina em outro turno, o agente da sessão principal valida o retorno e entrega um único bloco Markdown. O relatório inclui apenas os avisos aplicáveis e o resultado da revisão. As hipóteses descartadas ficam fora da resposta.

Os achados vêm em ordem de gravidade, de **bloqueia** a **importante** e **menor**. Cada item descreve o cenário, o efeito, como corrigir e onde procurar. Exemplo fictício de um achado:

```markdown
### 1. Cancelar duas vezes devolve o estoque em dobro — importante

Se a confirmação demorar e o cancelamento for repetido, a loja
pode vender unidades que já não tem. O saldo deve voltar uma vez.

Como corrigir: devolver apenas as unidades ainda pendentes.

Onde: cancelamento do pedido
  `src/Pedido.php:42`
```

| Mensagem | Como interpretar |
|---|---|
| `Etapa de contexto concluída sem achados.` | A etapa terminou. Use o mesmo comando de revisão para executar a próxima. |
| `Nenhum achado.` | O ciclo terminou sem problemas confirmados. Confira também os avisos sobre testes ou requisitos indisponíveis. |
| `(ainda pendente)` | A revisão confirmou novamente o problema e mostra o diagnóstico completo, mesmo sem achados novos. |
| `Revisão pendente` | Há um trabalho do Orca a acompanhar. A retomada consulta o envio existente. |
| `Revisão incompleta` | Faltou cobertura, houve falha ou a versão mudou durante a análise. Resolva o motivo indicado e repita o pedido. |

Problemas antigos ligados ao fluxo aparecem como `(já existia)` até a separação. Quando outra branch, MR, chamado ou assunto assume o problema, a revisão guarda a causa e o destino na memória local. A mesma pendência sai das demais entregas mesmo sem commit ou merge. A revisão continua apontando regressões, requisitos não atendidos e problemas no próprio destino.

Use `/revisao memoria` para consultar os vínculos e `/revisao memoria desvincular <id>` para retirar uma separação.

## Memória

A memória transforma comentários técnicos do Clayton em **perguntas para conferir no código atual**. Por exemplo, ao revisar um cancelamento, a skill pode verificar se ainda há estoque a devolver depois de uma entrega. Só há achado se o caminho atual demonstrar o erro.

Durante a leitura das discussões da MR, o coordenador confere a autoria de cada nota pelo perfil vinculado no servidor e pelo ID da conta. Considera respostas, edições e tópicos resolvidos. Sem identificação segura ou acesso ao GitLab, usa o histórico local disponível e avisa da limitação.

A consulta normal recupera até quatro perguntas relevantes para a mudança, mesmo antes de abrir uma MR. Entram riscos confirmados e situações refutadas cuja proteção vale conferir. Hipóteses e notas retiradas ficam fora. O histórico não reescreve as instruções da skill.

| Pedido na conversa | Resultado |
|---|---|
| `/revisao memoria` | Mostra os aprendizados do projeto por assunto, estado, MR e nota |
| `/revisao memoria aprender 157 161` | Lê especificamente as MRs indicadas, inclusive encerradas, e informa o que mudou |
| `/revisao memoria esquecer 157 12345` | Apaga a síntese da nota 12345 da MR 157. Uma leitura futura pode importá-la novamente. |

Esses pedidos de memória dispensam testes e revisores. A revisão normal aproveita as discussões da MR atual. Não há sincronização em segundo plano nem varredura automática de todas as MRs.

### Onde ficam os dados

O diretório padrão é `~/.local/state/revisao/`. Com `XDG_STATE_HOME` definido, o caminho é `$XDG_STATE_HOME/revisao/`. Os scripts recusam gravar dentro do projeto revisado.

| Arquivo local | Conteúdo e separação |
|---|---|
| `memoria.sqlite3` | Perfil por servidor, separações e sínteses por host e caminho completo de `origin`. Branches e clones SSH e HTTPS do mesmo projeto compartilham o histórico local. |
| `ciclos.sqlite3` | Etapa, versão, identificador de trabalho, referências curtas às pendências, contador e último resultado dos testes por escopo. O ciclo distingue worktree, branch, modo, base e tarefa. |

As sínteses guardam referências e evidências curtas. Evite incluir código, comentários integrais, dados pessoais ou credenciais. Os bancos ficam na máquina do usuário, fora do Git.

## Retomada

- **Fechou a sessão?** Abra o mesmo worktree com o mesmo usuário, armazenamento e escopo. Peça `/revisao` novamente. Se mudou de modo ou de base, a skill pode abrir outro ciclo.
- **A MR só apareceu depois?** A skill pode vincular o ciclo sem identificador à mesma tarefa e retomar a etapa salva. Se a MR já tiver ciclo próprio, ele prevalece. Uma pergunta sobre o resultado não reinicia a revisão.
- **O código mudou durante a análise?** O resultado antigo perde a validade. Repita a revisão com a versão atual.
- **O Orca já está trabalhando?** Aguarde o resultado. Em outra chamada, a skill procura o trabalho anterior antes de enviar qualquer novo pedido.
- **Faltou um agente ou o Claude?** A etapa fica pendente. Confira a delegação, o acesso ao Orca e a disponibilidade da skill nativa no Claude Code.
- **Sem Python ou SQLite?** A revisão pode seguir na sessão, com aviso. A retomada entre sessões e a memória persistente ficam comprometidas.
- **Começou outra tarefa na mesma branch?** Peça para reiniciar o ciclo. A skill primeiro verifica se há trabalho ativo. Depois de um ciclo concluído, o próximo pedido já começa pelo contexto.

## Manutenção

| Para entender ou alterar | Consulte |
|---|---|
| Entrada, modos e sequência | [SKILL.md](SKILL.md) e [fluxo](references/fluxo.md) |
| Escolha da base e inventário | [escopo.py](scripts/escopo.py) e [cobertura](references/cobertura.md) |
| Leitura do código | [roteiro](references/roteiro.md), [pistas.py](scripts/pistas.py), [lotes](references/lote.md), [checklist](references/checklist.md) e [Graphify](references/graphify.md) |
| Progressão e retomada | [ciclo](references/ciclo.md), [ciclo.py](scripts/ciclo.py) e [Orca](references/orca.md) |
| Revisores e relatório | [independente](references/segunda-passada.md), [adversarial](references/adversarial.md), [validação local](references/validador.md) e [saída](references/saida.md) |
| Aprendizado | [regras de memória](references/memoria.md) e [memoria.py](scripts/memoria.py) |

Para testar a própria skill, execute na raiz do repositório **Skills**.

```bash
bash revisao/evals/sincronizacao.sh
python3 revisao/evals/ciclo.py
python3 revisao/evals/memoria.py
```

Esses testes usam projetos temporários. Para avaliar a detecção de bugs reais pelos modelos, siga o [guia de avaliação](evals/run.md) e consulte os [cenários](evals/evals.json) e o [ensaio histórico](evals/historico-2026-12-21.md).
