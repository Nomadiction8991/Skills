# /revisao

Revise uma branch antes do merge, incluindo o que ainda está no seu computador. Abra o projeto no agente e digite `/revisao`. Se houver problemas, corrija o código e repita o comando. A skill retoma a etapa que encontrou o problema e confere a mudança inteira de novo.

A revisão é somente leitura no projeto e nas integrações. Ela pode executar testes em ambiente isolado. Não aplica correções, cria commits ou publica comentários na MR.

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

Em `filho-2`, a base esperada é `filho-1`. Se você tiver três commits, três arquivos no stage e doze com mudanças locais, basta pedir `/revisao`. Mesmo quando um arquivo aparece em várias partes, a skill confere cada alteração e o resultado combinado. Em `filho-3`, a base esperada é `main`.

O Git nem sempre registra de qual branch outra nasceu. A skill procura evidências na configuração, na hierarquia do Orca, no histórico local de criação e troca de branches, no upstream e nos commits. Quando necessário, confere o destino da MR aberta. Se a dúvida persistir, pede a base. Na raiz sem pai confirmado, revisa as mudanças locais e avisa da limitação.

A comparação começa no ancestral comum. Assim, commits feitos **só no pai** depois da separação ficam fora da revisão da filha.

## Etapas

**Uma chamada pode percorrer as quatro etapas.** Cada revisor só começa quando o anterior terminou de conferir todo o escopo sem achados ou pendências.

| Ordem | Quem revisa | O que procura |
|---|---|---|
| 1. Contexto | O modelo da conversa atual | Compara o pedido com a implementação, os testes e os fluxos afetados |
| 2. Independente | Um agente novo, sem os veredictos anteriores | Parte de telas, respostas e outros consumidores para descobrir contratos quebrados |
| 3. Adversarial | Outro agente em contexto separado | Examina cenários como repetição, cancelamento, concorrência, falha parcial e dados antigos |
| 4. Claude | Claude Code via Orca, Opus com esforço `medium` | Executa a skill nativa `/code-review medium` no mesmo escopo e confere trechos omitidos |

As três primeiras etapas usam as escolhas da sessão. Só a última fixa modelo e esforço. Para chegar ao Claude, a versão do código precisa ser a mesma que passou na etapa adversarial.

### Exemplo de três chamadas

1. A primeira revisão encontra um saldo duplicado no contexto atual. A rodada termina ali.
2. Você corrige e pede `/revisao`. A etapa de contexto passa. O agente independente descobre que uma tela ainda lê o saldo antigo. A rodada para antes da etapa adversarial.
3. Depois da segunda correção, `/revisao` retoma a etapa independente. Se ela e a adversarial passarem, o Claude entra na mesma chamada. Se ele também passar, o ciclo termina.

Se o próprio Claude encontrar um problema, repetir o comando com o mesmo código reconfere a pendência localmente. Depois de uma mudança no código, a revisão volta à etapa adversarial antes de um novo envio ao Claude.

### Como a skill controla o custo

- O coordenador prepara o inventário e executa a suíte do projeto uma vez por chamada, quando houver ambiente seguro. Os revisores recebem o escopo e consultam o código diretamente.
- Com Graphify, a skill consulta o grafo existente e reaproveita um mapa curto de relações. Confere os caminhos no código. Sem grafo, usa Git e busca textual. A revisão não gera nem atualiza o índice.
- Suspeitas importantes ou bloqueadoras podem passar juntas por um validador na própria etapa. Ele verifica as evidências antes da decisão de avançar.
- Encontrar qualquer problema confirmado, mesmo menor, encerra a rodada. A próxima rodada depende de outro pedido seu.

## Relatório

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
| `Nenhum achado.` | O ciclo terminou sem problemas confirmados. Confira também os avisos sobre testes ou requisitos indisponíveis. |
| `Nenhum achado novo. Ainda há problemas em aberto na revisão anterior.` | O problema continua válido em uma discussão aberta. A rodada parou sem duplicar o comentário. |
| `Revisão pendente` | Há um trabalho do Orca a acompanhar. A retomada consulta o envio existente. |
| `Revisão incompleta` | Faltou cobertura, houve falha ou a versão mudou durante a análise. Resolva o motivo indicado e repita o pedido. |

Problemas anteriores à mudança que afetam o fluxo revisado recebem a marca `(já existia)`. Uma discussão resolvida pode voltar ao relatório se o código ainda reproduzir o problema.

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
| `memoria.sqlite3` | Perfil por servidor e sínteses por host e caminho completo de `origin`. Branches e clones SSH e HTTPS do mesmo projeto compartilham o histórico local. |
| `ciclos.sqlite3` | Etapa, versão, identificador de trabalho e referências curtas às pendências. O ciclo distingue worktree, branch, modo, base e tarefa. |

As sínteses guardam referências e evidências curtas. Evite incluir código, comentários integrais, dados pessoais ou credenciais. Os bancos ficam na máquina do usuário, fora do Git.

## Retomada

- **Fechou a sessão?** Abra o mesmo worktree com o mesmo usuário, armazenamento e escopo. Peça `/revisao` novamente. Se mudou de modo ou de base, a skill pode abrir outro ciclo.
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
| Revisores e relatório | [independente](references/segunda-passada.md), [adversarial](references/adversarial.md), [validador](references/validador.md) e [saída](references/saida.md) |
| Aprendizado | [regras de memória](references/memoria.md) e [memoria.py](scripts/memoria.py) |

Para testar a própria skill, execute na raiz do repositório **Skills**.

```bash
python3 revisao/evals/ciclo.py
python3 revisao/evals/memoria.py
```

Esses testes usam projetos temporários. Para avaliar a detecção de bugs reais pelos modelos, siga o [guia de avaliação](evals/run.md) e consulte os [cenários](evals/evals.json) e o [ensaio histórico](evals/historico-2026-12-21.md).
