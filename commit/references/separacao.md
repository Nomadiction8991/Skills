# Referência — Análise de Separação (minuciosa)

Fonte única dos critérios do Passo 2.5 de `fluxo.md`. Base: Google eng-practices "Small CLs" (https://google.github.io/eng-practices/review/developer/small-cls.html), Graphite "Stacked diffs" (https://graphite.com/guides/stacked-diffs) e stacking.dev (https://www.stacking.dev/).

## Princípio

**Separa por problema, nunca por tamanho.** Cada MR resolve **uma coisa só** e se sustenta sozinha. Não existe limite de linhas, de arquivos, de commits ou de branches na pilha: 1 linha de outro problema já é motivo para separar; 2000 linhas de um problema só (ex.: rename em todos os usos) ficam juntas. Pilhas de 5–10 MRs são normais quando há 5–10 problemas.

Leia o `REVIEW.md` e os demais guias aplicáveis antes de recomendar a divisão. Compare cada correção com o objetivo da branch, inclusive com mudanças já commitadas. Uma correção pedida durante a revisão pode resolver outro problema.

## Procurar trabalho existente

Antes de propor uma branch para cada assunto, consulte a memória compartilhada da skill `revisao`, seguindo `../../revisao/references/memoria.md` quando ambas estiverem lado a lado. Localize `scripts/memoria.py` na instalação da skill `revisao` se necessário e execute `consultar` com termos do assunto na raiz do projeto. Se não estiver disponível, prossiga com Git e informe a limitação.

Liste branches locais e referências remotas com `git for-each-ref` e worktrees com `git worktree list --porcelain`. Busque candidatos por assunto, caminhos e histórico, inclusive branches sem nome sugestivo. Para cada candidato relevante, compare os commits exclusivos com a base usando `git log` e `git diff`. Se houver worktree, confira seu `git status`, diff do índice, alterações locais e arquivos novos, sem modificá-los. Use também o chamado ou MR acessível como contexto. Referências remotas desatualizadas e worktrees indisponíveis são limitações, não prova de ausência. Não faça checkout nem altere o trabalho durante a pesquisa.

Compare causa, cenário, efeito e objetivo. Nome semelhante ou arquivo compartilhado sozinho não confirma o vínculo. Distinga solução completa, trabalho parcial e candidatos inconclusivos. Se várias branches forem compatíveis, compare seus conteúdos e destaque a ambiguidade. O trabalho atual pode ser parcialmente duplicado ou complementar.

Ao confirmar que outra branch já assumiu a mesma causa, registre a causa, o destino e a evidência com `memoria.py separar`, conforme `memoria.md`. Informe no plano a branch existente e sua worktree, o que ela já cobre e o que ainda falta. Reutilize esse destino para a parte complementar, sem criar outra branch para o mesmo assunto. Se já estiver integralmente implementada, evite duplicar a mudança. Preserve as demais alterações e não sobrescreva trabalho da worktree. Só considere uma branch nova quando a busca não identificar destino adequado. Caso a busca esteja incompleta, informe o que faltou e apresente a conclusão como provisória.

Quando a execução da separação for autorizada, aplique apenas a diferença necessária ao destino existente, conferindo índice e alterações locais antes e depois. Use patch e `git apply --check` ou uma cópia temporária para verificar conflitos. Preserve estágio e alterações existentes, inclusive arquivos novos. Em conflito ou dúvida de propriedade, mantenha as duas versões e informe o impedimento. Valide o resultado no destino e a distribuição do trabalho, sem exigir que os diffs históricos da branch existente sejam iguais aos pendentes originais.

## Procedimento (não pular etapa)

1. **Inventário completo:** liste cada arquivo pendente e, dentro dele, cada hunk (`git diff -U0` / `git add -p` como leitura). Arquivo novo, apagado e renomeado também entram.
2. **Classifique cada hunk** com: (a) qual **problema/objetivo** ele atende (bug X, feature Y, refactor Z, config, dependência, doc, teste de quê); (b) natureza (`feat`, `fix`, `refactor`, `chore`, `test`, `docs`); (c) camada (schema/migration, model/regra, serviço/API, tela, config/infra).
3. **Agrupe em unidades** = hunks que atendem ao mesmo problema.
4. **Mapeie dependências** entre unidades: para objetivos distintos, avalie A sem B e B sem A sobre a base comum. Identifique o requisito, contrato ou teste necessário que falha em cada sentido. Se ambos funcionam isoladamente, recomende branches irmãs. Código compartilhado, conflito provável, testes já aprovados e custo de repetir a revisão não criam dependência. Se uma direção falhar, demonstre o motivo antes de empilhar.
5. **Aplique os critérios** abaixo, hunk a hunk e unidade a unidade.
6. **Confira a cobertura:** todo hunk está em exatamente uma unidade, com o motivo. Nada sobrando, nada duplicado.
7. **Devolva** o plano com a justificativa de cada separação **e** de cada coisa mantida junto.

## Separa (cada item vira MR própria)

- **Problemas diferentes:** dois bugs distintos, bug + feature, duas features independentes — mesmo que mexam no mesmo arquivo (partição cirúrgica).
- **Refactor/renomeação/movimentação/limpeza** que não muda comportamento → MR própria, **antes** da feature que se apoia nela. Refactor que muda comportamento nunca vai de carona.
- **Mudança de comportamento não pedida** junto de uma correção (ex.: hardening, validação nova, campo deixou de ser aceito) → MR própria.
- **Formatação/estilo em massa** (lint, indentação, ordenação de imports) → MR própria, sem lógica junto.
- **Dependência nova ou atualização de pacote** sem relação direta com o problema → MR própria (com lockfile junto).
- **Config/infra/pipeline** (CI, Docker, env) que não é exigida pela mudança → MR própria.
- **Documentação** independente do código alterado → MR própria.
- **Camadas de uma mesma feature grande**, quando cada uma se sustenta: schema/migration → model/regra + testes → API/serviço → tela. Empilhadas, de baixo para cima.
- **Mudanças que exigem revisores diferentes** (ex.: fiscal vs. tela; contrato/proto vs. quem consome) quando dá para isolar sem quebrar.

## Mantém junto (nunca separar)

- **Teste com o código que testa** — vai na mesma MR, não importa a pasta.
- **API/método/tabela nova com pelo menos um uso** na mesma MR, ou na base de uma pilha que mergeia junta (nada de órfão — `particao-cirurgica.md`).
- **Renomeação de símbolo e todos os seus usos.**
- **Condição/expressão única** (não se divide uma linha lógica).
- **Migration + código que passa a depender dela**, quando um sem o outro quebra.
- **Pequena limpeza no próprio trecho alterado** (ex.: variável renomeada na função que o fix tocou) — pode ir junto, declarada no corpo.
- **Qualquer corte que deixe uma MR sem compilar, sem passar nos testes ou sem fazer sentido sozinha.**

## Ordem da pilha

- Fundação antes do consumidor: refactor → schema → regra → API → tela.
- Unidade independente sai lado a lado da base, nunca aninhada à toa.
- Cada branch passa nos testes sozinha; a pilha interligada mergeia junta (`particao-cirurgica.md`).

## Saída da avaliação

Para cada unidade: problema que resolve, natureza, hunks/arquivos (com linhas), de quem depende, por que separa ou por que fica junto. No fim: tabela de cobertura (hunk → unidade) e o que não separa bem, com o motivo.
