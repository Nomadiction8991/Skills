# /revisao

Revise uma branch antes do merge, incluindo o que ainda está no seu computador. Abra o projeto no agente e digite `/revisao`. As três etapas rodam em sequência. Se houver problemas, a revisão para: corrija o código e repita o comando. A skill retoma a etapa que encontrou o problema e confere a mudança inteira de novo.

Antes da análise, a skill atualiza a sua branch sobre o pai. Também limpa o que já foi integrado. A análise seguinte é somente leitura no projeto e nas integrações. Ela pode executar testes em ambiente isolado. Não aplica correções, faz push ou publica comentários na MR.

[Instalação](#instalação) · [Uso](#uso) · [Etapas](#etapas) · [Retomada](#retomada) · [Relatório](#relatório) · [Memória](#memória) · [Manutenção](#manutenção)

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
| Comparação e regras das etapas | Git e Python 3.9 ou superior |
| **ai-memory, obrigatório** | MCP autenticado no agente. Guarda etapas, relatórios e regras do projeto. |
| **Serena, obrigatório** | MCP para navegar no código |
| Revisores independentes | Delegação com contexto separado no agente atual ou via Orca |
| Etapa Claude | Orca com acesso ao worktree atual, Claude Code, Opus e a skill nativa `/code-review` |
| Discussões e aprendizado de uma MR | Acesso autenticado de leitura ao GitLab e `origin` identificável |
| Índice de reserva, opcional | Graphify. Se `graphify-out/` já existe e o Git a ignora, a revisão só a mantém atualizada. |
| Documentação de bibliotecas, opcional | MCP Context7 |

Sem o ai-memory ou o Serena, a skill não começa: ela mostra o que falta e [como instalar](references/requisitos.md).

## Uso

Digite `/revisao`. Não há argumentos: a skill sempre revisa a **branch inteira**, ou seja, commits desde o pai, stage, mudanças locais e arquivos novos.

Você também pode perguntar "onde parou a revisão?", "o que está sendo feito no projeto?", "já tem alguém fazendo isso?" ou pedir para consultar, aprender ou esquecer algo da memória. Isso não inicia uma revisão.

Antes de revisar, a skill busca o remoto e atualiza a cadeia até a branch atual, por exemplo `main`, depois `filho-1`, depois `filho-2`. Edições locais e stage são preservados. Se houver conflito ou dúvida, ela restaura e avisa. Depois limpa por completo as branches já integradas: worktree, terminais, containers, volumes exclusivos e arquivos locais, inclusive `.env` e banco local. Só mantém a pasta se houver código sem commit que não está no destino ou um agente trabalhando nela. Veja [limpeza](references/limpeza.md).

A regra é **1 branch = 1 worktree = 1 MR = 1 assunto**. Assuntos misturados viram achado `importante`, com a branch de destino de cada um. Quando uma branch depende de outra, a skill define pai e filha no Git e no Orca. Quem divide o código é o `/commit separar`. Veja [empilhamento](references/empilhamento.md).

As regras do projeto vêm de `AGENTS.md`, `CLAUDE.md`, `REVIEW.md` e `REVIEWER.md`.

## Etapas

As três etapas são obrigatórias. Quando uma termina sem achados, a próxima começa sozinha, do zero, como se você tivesse digitado `/revisao` de novo. Com qualquer achado, a skill mostra o relatório e para.

| Etapa | Quem revisa | Avança quando |
|---|---|---|
| 1. Contexto | O modelo da conversa | Não há nenhum achado |
| 2. Independente | Um agente novo, sem ver as conclusões anteriores. Também tenta quebrar cada fluxo. | Não há nenhum achado |
| 3. Claude | Claude Code via Orca, com `/code-review` | Não há nenhum achado. O ciclo termina. |

Qualquer achado, inclusive `menor`, repete a etapa depois da correção. Se ela sair limpa, a revisão segue para as etapas restantes.

Os testes são escolhidos pelo impacto e reaproveitados enquanto o código for o mesmo. Mudança crítica, impacto incerto, quinta versão sem suíte completa e etapa Claude exigem a suíte completa.

A etapa Claude usa sempre a `/code-review` interna do Claude Code. Se você tiver uma skill ou comando pessoal com esse nome, a revisão a move para `skills-desativadas/`, na mesma pasta de configuração, e avisa. Nada é apagado. Se ela for do projeto, a revisão só avisa.

## Retomada

O progresso fica no **ai-memory**, por branch, não por sessão. Outra sessão, agente ou máquina continua com as pendências e o último relatório.

| O que mudou | Efeito |
|---|---|
| Sessão, número da MR, commit ou stage | Continua de onde parou |
| A `main` avançou | Continua, com testes refeitos |
| Você corrigiu os achados | Repete a etapa que os encontrou. Se foi o Claude, volta à independente. |
| Outra mudança depois de uma etapa limpa | Volta ao contexto |
| Outra branch | Revisão própria |
| Outra tarefa na mesma branch | Peça para reiniciar |

Não há banco local. As páginas ficam em `revisao/` e `branches/` no projeto do ai-memory e estão descritas em [memoria.md](references/memoria.md). O texto do relatório também vai para lá, sem código ou segredos.

## Relatório

Um bloco Markdown com os achados do mais grave ao menor. Cada um diz o que acontece, como corrigir e onde.

| Mensagem | Significado |
|---|---|
| `... sem achados. Iniciando ...` | Uma etapa passou e a próxima já começou. Não precisa fazer nada. |
| `Nenhum achado.` | As três etapas passaram |
| `(ainda pendente)` | Já relatado e confirmado de novo |
| `(já existia)` | Problema anterior à mudança, ligado ao mesmo fluxo |
| `Revisão pendente` | Um revisor do Orca está trabalhando |
| `Revisão incompleta` | Faltou algo. Resolva o motivo indicado e repita. |

## Memória

A skill transforma notas técnicas de um revisor de referência em perguntas para conferir no código atual. Diga uma vez quem é essa pessoa no seu GitLab. Também guarda problemas que você separou em outra branch, para não cobrá-los de novo, e mantém um [panorama](references/panorama.md) das branches para avisar quando outra branch cuida do mesmo assunto. Detalhes em [memoria.md](references/memoria.md).

## Manutenção

| Para alterar | Consulte |
|---|---|
| Entrada e sequência | [SKILL.md](SKILL.md) e [fluxo](references/fluxo.md) |
| Atualização da branch | [sincronizacao](references/sincronizacao.md), [wip](references/wip.md), [empilhamento](references/empilhamento.md) e [limpeza](references/limpeza.md) |
| Etapas e retomada | [ciclo](references/ciclo.md), [ciclo.py](scripts/ciclo.py), [nativa.py](scripts/nativa.py) e [orca](references/orca.md) |
| Como analisar | [revisor](references/revisor.md), [checklist](references/checklist.md), [lote](references/lote.md) e [navegacao](references/navegacao.md) |
| Testes do projeto | [testes](references/testes.md) |
| Visão das branches | [panorama](references/panorama.md) e [panorama.py](scripts/panorama.py) |
| Relatório | [saida](references/saida.md) |
| Ferramentas obrigatórias | [requisitos](references/requisitos.md) |
| Regras de um projeto específico | Guias do repositório ou `revisao/regras.md` no ai-memory |

Na raiz do repositório Skills, `bash revisao/evals/rodar.sh` executa todos os testes automáticos. Para medir a detecção de bugs, siga o [guia de avaliação](evals/run.md) e o [ensaio histórico](evals/historico-2026-12-21.md).
