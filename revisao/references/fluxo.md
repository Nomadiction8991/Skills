# Fluxo da revisão — fonte única

Leia `ciclo.md`. Após identificar escopo e tarefa em 1–2, antes de encerrar por diff vazio ou iniciar a análise, abra o ciclo e resolva qualquer dispatch pendente conforme `orca.md`. Em uma nova rodada, o coordenador executa 1–4 em cada chamada, escolhe o revisor da etapa e aplica 6–9 a cada resultado. Nunca rode revisores em paralelo.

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

Use a skill `mr` ou a integração disponível em leitura. Confira pedido e discussões gerais e de linha, inclusive resolvidas. Se a MR estiver fechada ou mergeada, avise e pergunte se continua. Rascunho ou nova chamada sem commit novo segue normalmente. Sem acesso, informe a limitação e prossiga com os dados locais.

Siga `memoria.md` antes de analisar o código. O coordenador consulta o histórico local mesmo sem MR aberta. Se houver discussões, aproveite a leitura para aprender com as notas do Clayton. Não repita as chamadas por agente.

## 3. Preparar o contexto (uma vez)

1. **Guias do repo:** `AGENTS.md`, `CLAUDE.md` e `REVIEW.md` da raiz e de todos os diretórios ancestrais até a pasta de cada arquivo tocado. Regra só vale para arquivo cujo caminho começa pela pasta do guia. `REVIEW.md` calibra severidade.
2. **Preferências globais do usuário:** `~/.claude/CLAUDE.md` e `~/.codex/AGENTS.md` (se existirem), em especial seções por projeto. Achado só de área declarada descontinuada → menção breve, nunca `bloqueia`/`importante`.
3. **Dor da mudança:** descrição da MR, commits, ticket citado (skill `chamado-tomticket` para `tt-XXXX`) e spec em `docs/`/`openspec/`.
4. **Leitura:** cubra todos os trechos alterados e os arquivos novos inteiros. Em arquivos existentes, leia a unidade afetada completa, as guardas, os chamadores e o método irmão. Amplie até o arquivo inteiro quando houver dependência implícita, contexto insuficiente ou impacto transversal.

## 4. Testes

Só o coordenador roda a suíte completa, uma vez por chamada em ambiente de teste isolado, no container do projeto quando houver. Na retomada do mesmo dispatch e versão, reutilize o resultado disponível. Confira o código de saída, resumo e detalhes das falhas sem enviar logs completos aos agentes. Comando, nesta ordem: `Makefile`, `AGENTS.md`/`CLAUDE.md`/`README.md`, `package.json`, `composer.json`, `pyproject.toml`, `cargo`, `test.sh`. Falha causada pelo diff = achado `bloqueia`. Sem como rodar com segurança na versão em análise → aviso de testes não executados de `saida.md`.

## 5. Revisar e pesquisar

Na etapa contexto, execute os itens abaixo. Nas etapas independente e adversarial, delegue conforme `ciclo.md`. Na final, siga `orca.md`. Na primeira etapa executada na chamada, some os achados do passo 4. Em todas, reconfira as pendências anteriores no código atual e confira as evidências antes de validar.

1. Siga `roteiro.md` por fluxo. Em cada lote, confira os itens aplicáveis de `checklist.md`, com busca global onde o item pede. Se faltou evidência, aplique `lote.md` especificamente à lacuna antes de encerrar. Ao final, confira a cobertura do checklist inteiro e converta as suspeitas em achados no formato de lá.
2. Junte as dúvidas que surgirem e verifique no código e em fontes primárias quando necessário. Registre a prova ou motivo do descarte. Decisão interna fica fora do relatório. Uma lacuna técnica que impeça a verificação mantém a etapa pendente.
3. Confira você mesmo cada achado no código atual antes de mantê-lo (exceto `bloqueia`/`importante`, que vão ao validador).

## 6. Validador

Lance **um único** validador por passada, com a delegação nativa disponível (sem fixar modelo ou effort — usa o padrão da sessão), em primeiro plano. Prompt: `Leia <caminho absoluto>/references/validador.md e siga-o.` + a lista de achados `bloqueia`/`importante` (formato do checklist) + comandos de leitura das camadas afetadas, símbolos, locais e requisitos relevantes. O validador consulta o código diretamente. Evite copiar o diff inteiro. Não envie os achados `menor`; você mesmo já os conferiu.

- `descartado` → sai do relatório.
- `pergunta` → fica fora do relatório.
- Sem achado `bloqueia`/`importante` → não lance. Validador indisponível ou resposta parcial → não repita a chamada; confira você mesmo cada achado.

## 7. Comentários anteriores

Não repita o mesmo diagnóstico em discussão aberta. Se ele continuar válido, mantenha-o como achado para bloquear o avanço e use o aviso de `saida.md`. Se uma discussão foi resolvida, confira o código. Reporte o problema se persistir ou tiver voltado. Trate cada nova causa ou consequência distinta por seu próprio mérito.

## 8. Filtrar e ordenar

Aplique os critérios de evidência e escopo de `checklist.md`. Exclua preferências pessoais e alertas de estilo já cobertos pelo formatador sem impacto. Una ocorrências da mesma causa preservando os locais afetados. Inclua todo achado confirmado, inclusive menor, em ordem de severidade.

## 9. Decidir a próxima etapa

Releia as divergências observadas que ficaram de fora. Procure evidência independente antes de aceitar um descarte baseado só em comentário ou teste da própria implementação. Compare os registros de cada lote com os achados filtrados conforme `roteiro.md`, seção 3. Suspeita sem destino exige conferência antes de concluir. Se uma nova evidência mudar o diagnóstico, confira o caso antes de aplicar `ciclo.md` ao resultado filtrado. Se avançar, volte ao passo 5 com o novo revisor, sem repetir a preparação nem os testes. Se parar, entregue pelo passo 10.

## 10. Entregar

Formato em `saida.md`.

## Limites da revisão

Somente leitura no projeto e nas integrações. Sem correções, escrita Git ou publicação. Só o coordenador grava o estado do ciclo e a memória de revisão fora do projeto, via `scripts/ciclo.py` e `scripts/memoria.py`. Não avalie o texto da MR, tamanho da mudança ou divisão de commits e branches. Não divulgue achados provisórios.
