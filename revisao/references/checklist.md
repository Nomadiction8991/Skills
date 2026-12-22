# Checklist por fluxo

Use com `roteiro.md`. As perguntas orientam a busca. Para relatar, identifique o local, o cenário alcançável, o efeito e a evidência do comportamento esperado. Para uma convenção, mostre o desvio e a regra aplicável. Procure uma proteção ou exceção que invalide a suspeita.

## Escopo

- Compare antes e depois, inclusive remoções, arquivos novos inteiros, métodos irmãos, chamadores e testes. Registre a camada em que o problema ocorre.
- Compare o cenário com a base do recorte, inclusive quando uma correção saiu do diff desde a última rodada. Relate o que a mudança introduz, agrava, torna alcançável ou deixa de atender em um requisito da entrega. Isso prevalece sobre qualquer separação anterior.
- Até a separação, relate como `(já existia)` o problema anterior comprovado que afeta o fluxo, regra, dado ou tela revisados. Uma proposta de separação não encerra a pendência. Ignore problemas sem relação com o recorte.
- Depois da separação confirmada conforme `memoria.md`, classifique a mesma causa e efeito como `fora-do-escopo` nas demais entregas, mesmo se grave, sem commit ou sem merge. No destino, revise normalmente. Só o coordenador aplica a memória, inclusive aos retornos externos.
- Não exija integração, ordem de merge nem autorização para mexer no destino de um problema separado. “Pode arrumar” não inclui esses itens. Se a mudança paralela ainda estiver no diff, avalie sua coesão abaixo.
- Em área declarada descontinuada, limite achados restritos a ela a `menor`. Avalie separadamente impactos em áreas ativas.

## Coesão antes dos lotes

Compare o objetivo declarado no título e na descrição da MR com o chamado e o diff. Separe as mudanças da MR das que existem só no stage ou no disco. Para cada grupo, identifique o requisito que ele atende ou a dependência que o torna necessário. Confira especialmente refatorações, renomeações, reformatação, correções paralelas, infraestrutura, configuração, guias, dependências, lockfiles e migrações.

Para objetivos distintos, avalie A sem B e B sem A sobre a base comum. Registre o comportamento que falharia e o requisito afetado em cada direção. Se a entrega funciona sem a correção de um defeito da base e a correção funciona sozinha, são assuntos independentes. Isso vale inclusive para correções pedidas durante a revisão, em trechos vizinhos do mesmo método, com risco de conflito ou já testadas juntas. Separar em commits na mesma MR não cumpre a regra de um assunto por MR.

Quando o guia do projeto exigir coesão ou no `ello-delivery`, relate como `importante` cada mudança independente comprovada. Cite o trecho e explique por que a entrega funciona sem ele. Em `Como corrigir`, indique o objetivo da MR separada, sem criar branches ou propor uma divisão de commits. Preserve testes, documentação, configuração e demais ajustes necessários à entrega. Em outros projetos, avalie o impacto funcional conforme a seção 4.

Se o objetivo estiver indefinido, procure o requisito no chamado e nas especificações. Se ainda não houver base para decidir, use o aviso de pedido ausente de `saida.md`. Não deduza falta de coesão pelo número de arquivos ou pela redação da MR.

## 1. Correção e falhas

- Sintaxe, tipos, imports, assinatura e ordem dos argumentos. Confira argumentos extras ignorados e diferenças entre versão antiga e nova.
- Ausente, nulo, vazio, zero, listas, tipos legados, limites e conversões implícitas. Compare origem validada e valor gravado conforme `lote.md`.
- Dinheiro, arredondamento, fuso, datas e cálculos divergentes entre leitores.
- Sucesso falso, exceção sem tratamento, erro silencioso, resposta genérica que perdeu código ou motivo, limpeza que mascara a causa original.
- Timeout após efeito remoto bem-sucedido. Confira se a recuperação destrói dados, duplica uma operação ou consome uma sequência.

## 2. Dados, segurança e produção

- Para cada acesso restrito, confira a autorização efetiva, dono e escopo de loja ou organização, inclusive em operações em lote. Siga entrada externa até SQL, HTML, shell e atribuição de campos. Examine credenciais e dados pessoais em código, logs e respostas. Não reproduza segredos.
- Confira se exceções de desenvolvimento podem desativar autorização ou validação em produção. Siga a configuração efetiva até a rota, incluindo o papel do usuário e o filtro de loja.
- Em Docker, CI e shell, demonstre qual comando roda, em que ambiente e qual falha produz. Procure commits, pushes e operações destrutivas automáticas sem pedido explícito. Confira os gatilhos e as proteções por leitura, sem executar essas operações.
- Valide cada transição e operação auxiliar, inclusive repetição do destino com outros campos. Aplique `lote.md` às reversões, migrações, uploads e gravações. Verifique se um novo estado tem saída quando necessária.
- Simule escritas concorrentes e ordem de locks. Mostre a atualização perdida ou o efeito duplicado. Para filas e webhooks, simule mensagens antigas, duplicadas, fora de ordem e tentativas após falha.
- Confira validade de objetos e enums, filtros, ordenação, dados derivados duplicados, configuração paralela, certificados e mapeamentos de integrações.
- Uploads exigem análise da validação real do framework, tamanho, conteúdo e modo de servir o arquivo. Verifique leitura após remoção do recurso externo.
- Migrações e deploys precisam preservar registros antigos e compatibilidade durante a transição. Confira reversibilidade, duração de locks, escopo de temporários e funcionamento em outra máquina ou worktree.
- Dependências e infraestrutura: examine lockfile, versões, pacote abandonado ou vulnerável, serviço indisponível no pipeline, ambiente duplicado, host local fixo, dependências de desenvolvimento e ferramentas de teste expostas em produção. Em gerados, ignores e configurações locais, demonstre impacto ou violação de regra do projeto.

## 3. Testes

- Identifique a asserção que falharia para o defeito, inclusive caso negativo. Priorize saldo, autorização, estado persistido e resposta após falha. Verifique se o teste aceitaria falha em todas as chamadas.
- Antes de rodar, confira isolamento, ambiente, conexão e banco realmente usado. Não execute se houver risco a dados reais. Verifique dependência de tempo, ordem e estado compartilhado.

## 4. Contratos e manutenção

- Procure mudanças além do pedido, como lista fechada de campos, remoção de comportamento, novo retorno, exceção ou padrão. Busque todos os consumidores de assinaturas alteradas, incluindo views, jobs e testes.
- Confira consultas em laço, índice compatível com o filtro, paginação, volume real e chamadas externas por item.
- Para duplicação, abstração desnecessária, código morto, configuração local ou reinvenção de recurso existente, mostre a consequência ou regra violada. Verifique uso global antes de alegar que algo está morto.

## 5. Guias do projeto

No `ello-delivery`, aplique também `ello-delivery.md`. Confira cada regra escrita aplicável por diretório, inclusive idioma, comentários e cada método de teste alterado. Guarde a regra literal como evidência. Confira comentários que induzem comportamento incorreto.

## 6. Pedido

Compare cada requisito disponível com o caminho executável e o teste. Identifique entrega parcial, divergências de valores, mensagens e permissões. Sem pedido verificável, use o aviso de `saida.md`.

## 7. Negócio e fiscal

Compare regras existentes com as novas por entrada, estado e efeito. Confira preço exibido e cobrado, compensação, privacidade e finalidade dos dados. Para regras fiscais afetadas, pesquise a norma vigente, prazos, códigos, alíquotas e contingência nas fontes oficiais. Cite URL e item. Pesquise práticas de mercado só quando necessárias para verificar uma alegação relevante.

## 8. Frontend

Confira tela pequena, texto longo, vazio, carregamento, falha, foco, teclado e rótulos. Simule resposta atrasada, clique repetido, listeners e timers após navegação. Compare o contrato enviado e lido com o servidor.

## Severidade

Use a classificação específica do guia aplicável para o cenário comprovado. Na ausência dela, aplique os critérios abaixo. Por exemplo, se o guia classifica perda de dados ao desfazer uma migração como `importante`, use essa classificação para a reversão. Avalie separadamente perdas durante a aplicação.

- `bloqueia` — quebra de build, teste ou função principal, perda de dados, acesso indevido ou falha no requisito central.
- `importante` — resultado incorreto em cenário plausível ou lacuna de teste com risco demonstrado em regra crítica.
- `menor` — impacto baixo, dívida comprovada ou desvio de convenção aplicável.

## Formato do achado interno

Para afirmar um comportamento, cite `arquivo:linha` no caminho executável da camada revisada. Nomes de funções ou variáveis sozinhos não provam o efeito. Use um registro por causa. Informe severidade, arquivo e linha, camada, entrada, resultado real e esperado, prova, consumidores afetados e direção da correção. Indique um teste que distinguiria os dois resultados. Identifique se foi executado ou apenas proposto. A saída ao usuário segue `saida.md`.
