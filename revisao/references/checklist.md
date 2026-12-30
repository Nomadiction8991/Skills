# Checklist

As perguntas orientam a busca. Um achado precisa de local, cenário alcançável, efeito e prova do comportamento esperado.

## Escopo

- Relate o que a mudança introduz, agrava, torna alcançável ou deixa de atender no pedido.
- Problema anterior comprovado que afeta o fluxo, dado ou tela revisados: relate como `(já existia)`. Sem relação com o recorte: ignore.
- Causa já separada em outra entrega, confirmada em `memoria.md`: fora do escopo, salvo regressão ou requisito desta entrega. No destino, revise normalmente.
- Não relate preferência pessoal, estilo coberto pelo formatador, redação da MR ou quantidade de arquivos.

## Coesão

Regra fixa: 1 branch = 1 worktree = 1 MR = 1 assunto. Compare cada grupo de mudanças com o assunto da branch. Atenção a refatorações, correções paralelas, dependências, configuração, guias e migrações.

Para dois objetivos distintos, avalie A sem B e B sem A sobre a base. Se cada um funciona sozinho, são assuntos independentes, mesmo que estejam no mesmo método, já testados juntos ou pedidos durante a revisão. Commits separados na mesma MR não resolvem.

Relate como `importante`, mesmo sem guia, MR ou chamado que exija. Falta de MR não é motivo para só avisar: descubra o assunto pela branch e pelo código. Testes, documentação e configuração necessários à entrega ficam juntos. Quem coordena define destino e pilha conforme `empilhamento.md`.

## 1. Correção

- Tipos, imports, assinatura e ordem de argumentos. Argumento extra ignorado.
- Ausente, nulo, vazio, zero, lista no lugar de texto, conversão implícita e comparação frouxa.
- Dinheiro, arredondamento, fuso, datas e cálculos que divergem entre leitores.
- Sucesso falso, retorno de falha ignorado, erro silencioso, limpeza que esconde a causa.
- Tempo esgotado depois de efeito remoto concluído.

## 2. Dados, segurança e produção

- Autorização, dono e loja em cada acesso, inclusive em lote. Siga a entrada até SQL, HTML, shell e atribuição de campos.
- Credenciais ou dados pessoais expostos em constantes, logs ou respostas. Procure pelo nome do campo, listando só arquivo e linha. Não abra `.env`, chaves privadas ou cofres. Se um valor aparecer no diff, não o copie, teste ou repasse. Relate só arquivo, linha e tipo, e recomende a troca.
- Exceção de desenvolvimento que desliga proteção em produção.
- Transições de estado, repetição, concorrência e ordem de locks. Filas e webhooks com mensagem antiga, duplicada ou fora de ordem.
- Upload: validação real, tamanho, conteúdo e forma de servir o arquivo.
- Migração e deploy: registros antigos, versões convivendo, reversão, duração de lock e outra máquina ou worktree.
- Docker, CI e scripts: que comando roda, onde e que falha causa. Commit, push ou operação destrutiva automática.
- Dependências: lockfile, versão vulnerável ou abandonada, ferramenta de desenvolvimento em produção.

## 3. Testes

- Que asserção falharia com o defeito? Inclua o caso negativo. O teste passaria se todas as chamadas falhassem?
- Dependência de tempo, ordem ou estado compartilhado.

## 4. Contratos e manutenção

- Mudança além do pedido: campo que deixou de ser aceito, retorno, exceção ou padrão novo. Confira todos os consumidores, inclusive views, jobs e testes.
- Consulta em laço, índice, paginação, volume real e chamada externa por item.
- Duplicação, abstração ou código morto: só com consequência ou regra violada, após busca global.

## 5. Guias e pedido

- Confira cada regra escrita aplicável e guarde o texto literal.
- Compare cada requisito com o caminho executável e o teste. Procure entrega parcial e divergência de valor, mensagem ou permissão.

## 6. Negócio e fiscal

Compare regra antiga e nova por entrada, estado e efeito. Preço exibido e cobrado, compensação, privacidade. Regra fiscal: confira a norma vigente na fonte oficial e cite URL e item.

## 7. Tela

Tela pequena, texto longo, vazio, carregando, falha, foco, teclado e rótulos. Resposta atrasada, clique repetido e listeners após navegar. Contrato enviado e lido com o servidor.

## Severidade

A classificação do guia do projeto prevalece. Sem ela:

- `bloqueia`: quebra build, teste ou função principal, perde dados, dá acesso indevido ou falha no requisito central.
- `importante`: resultado errado em cenário plausível, ou falta de teste com risco demonstrado em regra crítica.
- `menor`: impacto baixo ou desvio de convenção escrita.

## Formato interno do achado

Severidade, `arquivo:linha` no caminho executável, camada, entrada, resultado real e esperado, prova, consumidores afetados, direção da correção e o teste que distinguiria os dois resultados. Um registro por causa. Nome de função ou variável não é prova.
