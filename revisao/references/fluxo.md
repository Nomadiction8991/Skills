# Fluxo da revisão — fonte única

Leia `ciclo.md`. Após identificar escopo e tarefa em 1–2, antes de encerrar por diff vazio ou iniciar a análise, abra o ciclo e resolva qualquer dispatch pendente conforme `orca.md`. Em uma nova rodada, o coordenador executa 1–4 em cada chamada (preparação comum a todas as etapas), escolhe o revisor da etapa e aplica 6–10 uma vez. Abra o ciclo uma única vez por pedido. Um evento do Orca só permite recuperar o trabalho já iniciado.

## 0. Sincronizar antes do inventário

Execute `sincronizacao.md` uma vez por novo pedido. Antes de mudar a versão, confira se há trabalho ativo do Orca neste worktree. Em retomada, preserve o escopo e siga `orca.md`. Só use a versão resultante da preparação para o inventário, o ciclo e os testes.

## 1. Capturar o diff

Primeiro liste caminhos, commits e símbolos alterados. Com `graphify-out/`, use `graphify.md` antes de ampliar a leitura. Sem grafo, use Git e busca textual. Leia os patches abaixo por fluxo, uma vez por camada.

| Modo | Comandos |
|---|---|
| auto | Siga o inventário abaixo. Combine commits, stage, alterações locais e novos. |
| git | `git status`; `git diff` + `git diff --cached`; `git ls-files --others --exclude-standard` (leia cada arquivo novo por inteiro); `git log --oneline -5` |
| branch | `git diff <base>...HEAD` + `git log <base>..HEAD --oneline` |
| ponto fixo | valida `git rev-parse <ponto>`; `git diff <ponto>...HEAD` + `git log <ponto>..HEAD --oneline` |

### Descoberta automática (padrão)

1. Na raiz do worktree execute `python3 "<skill>/scripts/escopo.py"`. Só acrescente `--base <ref>` se o usuário indicou a base ou para resolver uma ambiguidade. Para apenas commits, use o mesmo pai e só a camada commitada.
2. Use o pai imediato. O script consulta configuração, hierarquia do Orca, criação no reflog, checkout de origem, upstream distinto e grafo de commits do Git. A remota homônima da filha não é seu pai. Se a inferência for fraca (grafo, upstream, origem remota de um clone) confira o destino da MR aberta da própria branch. Se a origem for incerta, tente a MR, a hierarquia do Orca e os registros de criação antes de pedir a base. Sem Python, faça essas consultas manualmente. Não assuma main/master. Se o histórico confirmar que está na própria raiz sem pai, revise só as mudanças locais em modo git e informe a limitação.
3. `inicio` é o ancestral comum entre pai e HEAD. Leia `git diff <inicio> <head> --` para os commits exclusivos. Use `git log --oneline --name-status <pai>..<head> --` para localizar alterações sobrepostas ou revertidas. Abra os patches individuais desses caminhos e de qualquer commit cujo efeito o diff final não explique. Depois leia `git diff --cached <head> --`, `git diff --` e cada arquivo em `novos`. Para arquivos presentes em várias camadas, confira também o resultado integrado com `git diff <inicio> -- <caminho>`. Não inclua mudanças exclusivas do pai depois da bifurcação.
4. Reconcilie as quatro listas do inventário. Mudanças que se anulam em camadas distintas ainda precisam ser lidas. Aponte a camada afetada se o problema aparecer só no stage ou só no commit. Só pare por diff vazio se não houver commits exclusivos nem arquivos em nenhuma camada. Ao abrir o ciclo e antes de entregar, confira se a versão e o pai ainda correspondem ao inventário. Mudou → pendência.

- Escopo vazio confirmado no modo escolhido → resolva pendência do Orca antes de parar. Sem dispatch ativo, reinicie a etapa para contexto e avise que não há mudanças.
- Monte o inventário de `cobertura.md` antes da análise. Inclua lockfiles, gerados e vendored.

## 2. Contexto da MR ou PR

O coordenador consulta diretamente a MR e o chamado em leitura, sem delegar. Use as referências de `mr` e `chamado-tomticket` como guias. Sem acesso direto, informe a limitação. Confira pedido e discussões gerais e de linha, inclusive resolvidas. Se a MR estiver fechada ou mergeada, avise e pergunte se continua. Rascunho ou nova chamada sem commit novo segue normalmente. Sem acesso, informe a limitação e prossiga com os dados locais.

Siga `memoria.md` antes de analisar o código. O coordenador consulta o histórico local mesmo sem MR aberta. Se houver discussões, aproveite a leitura para aprender com as notas do Clayton. Não repita as chamadas por agente.

## 3. Preparar o contexto (uma vez)

1. **Guias do repo:** `AGENTS.md`, `CLAUDE.md` e `REVIEW.md` da raiz e de todos os diretórios ancestrais até a pasta de cada arquivo tocado. Regra só vale para arquivo cujo caminho começa pela pasta do guia. `REVIEW.md` orienta as verificações e a severidade. Antes dos lotes, o coordenador confere a coesão conforme `checklist.md`. No `ello-delivery`, inclua `ello-delivery.md` nos guias do coordenador e dos revisores. Valide as regras também na retomada de resultados externos.
2. **Preferências globais do usuário:** `~/.claude/CLAUDE.md` e `~/.codex/AGENTS.md` (se existirem), em especial seções por projeto. Achado só de área declarada descontinuada → menção breve, nunca `bloqueia`/`importante`.
3. **Dor da mudança:** descrição da MR, commits, ticket citado (skill `chamado-tomticket` para `tt-XXXX`) e spec em `docs/`/`openspec/`.
4. **Leitura:** cubra todos os trechos alterados e os arquivos novos inteiros. Em arquivos existentes, leia a unidade afetada completa, as guardas, os chamadores e o método irmão. Amplie até o arquivo inteiro quando houver dependência implícita, contexto insuficiente ou impacto transversal.

## 4. Testes

Siga `testes.md`. O coordenador usa o Graphify e o código para selecionar os testes afetados. Planeje com `ciclo.py` antes de executar. Só reutilize aprovações válidas. Com plano `executar`, prepare o ambiente conforme `testes.md` na própria chamada. Container desligado por si só não justifica pendência. Risco crítico, impacto incerto, quinta versão ou etapa Claude exigem aprovação da suíte completa. Com plano `reutilizar`, siga para a etapa salva sem executar testes de novo. Sem aprovação do plano, não declare a etapa limpa nem delegue. Continue a análise local possível e entregue achados ou aviso de pendência.

## 5. Revisar e pesquisar

Use a etapa retornada por `abrir`. Só em contexto faça pessoalmente a revisão dos itens abaixo. Nas etapas independente e adversarial, delegue conforme `ciclo.md`. Na final, siga `orca.md`. Antes do passo 6, se a resposta nativa for parcial, aplique a continuação de `ciclo.md` no mesmo pedido. Some os achados do passo 4. Reconfira as pendências anteriores no código atual e confira as evidências antes de validar.

1. Siga `roteiro.md` por fluxo. Em cada lote, confira os itens aplicáveis de `checklist.md`, com busca global onde o item pede. Se faltou evidência, aplique `lote.md` especificamente à lacuna antes de encerrar. Ao final, confira a cobertura do checklist inteiro e converta as suspeitas em achados no formato de lá.
2. Junte as dúvidas que surgirem e verifique no código e em fontes primárias quando necessário. Registre a prova ou motivo do descarte. Decisão interna fica fora do relatório. Uma lacuna técnica que impeça a verificação mantém a etapa pendente.
3. Confira pessoalmente os achados menores. Separe os graves para a conferência local do passo 6.

## 6. Validação pelo coordenador

Para cada suspeita `bloqueia` ou `importante`, aplique `validador.md` no próprio contexto, inclusive quando a suspeita vier de um revisor. Confira a camada exata e procure evidência contrária. Nunca abra um agente para validar. Descarte o que foi refutado e deixe decisões internas fora do relatório. Uma lacuna técnica mantém a revisão incompleta.

## 7. Comentários anteriores

Reconfira no código atual os achados anteriores e os problemas apontados em discussões abertas ou resolvidas. Aplique o mesmo filtro do passo 8 a cada causa, mesmo se já comentada na MR. Não publique comentários. Trate cada nova causa ou consequência distinta por seu próprio mérito.

## 8. Filtrar e ordenar

Aplique o escopo de `checklist.md` a todas as fontes, inclusive testes, memória, pendências, MR e revisores externos. Registre internamente a evidência da exclusão. Um item fora do escopo não gera aviso, pergunta, bloqueio nem nova pendência. Exclua preferências pessoais e alertas de estilo já cobertos pelo formatador sem impacto. Una ocorrências da mesma causa preservando os locais afetados. Inclua todo achado confirmado, inclusive menor, em ordem de severidade.

## 9. Decidir a próxima etapa

Antes de registrar o resultado, o coordenador reconcilia cada regra aplicável do `REVIEW.md` com a evidência e o destino do achado, inclusive no retorno de revisores. Confira a coesão do diff atual por objetivo e a reversão de cada migração conforme `lote.md`. Uma correção independente ainda presente no diff pode violar a coesão mesmo que o defeito original já tenha destino na memória. Se faltar evidência, complete a verificação antes de declarar a etapa limpa.

Releia as divergências observadas que ficaram de fora. Procure evidência independente antes de aceitar um descarte baseado só em comentário ou teste da própria implementação. Compare os registros de cada lote com os achados filtrados conforme `roteiro.md`, seção 3. Suspeita sem destino exige conferência antes de concluir. Se uma nova evidência mudar o diagnóstico, confira o caso antes de aplicar `ciclo.md` ao resultado filtrado. Entregue pelo passo 10 e encerre. Nunca volte ao passo 5 nessa chamada.

## 10. Entregar

O coordenador relê `saida.md` e monta a resposta com os avisos aplicáveis, os achados validados e o estado confirmado do ciclo. Aplique o mesmo formato quando a entrega ocorrer em outro turno após o retorno de um agente.

## Limites da revisão

A escrita Git local fica restrita ao passo 0 pelo coordenador. Depois da preparação, somente leitura no projeto e nas integrações. O coordenador pode iniciar e encerrar os serviços locais isolados necessários aos testes conforme `testes.md`. Sem correções no código ou publicação. Só o coordenador grava o estado do ciclo e a memória de revisão fora do projeto, via `scripts/ciclo.py` e `scripts/memoria.py`. Use o texto da MR para identificar o objetivo. Não avalie sua redação, tamanho da mudança ou divisão de commits e branches. A recomendação de MR separada fica restrita aos casos de coesão de `checklist.md`. Não divulgue achados provisórios.
