# Fluxo da revisão — fonte única

Você revisa sozinho, em uma passada, seguindo `checklist.md`. Só o nível completo usa um validador separado; se não sobrar nenhum achado, um agent faz a segunda passada (passo 10).

## 1. Capturar o diff

| Modo | Comandos |
|---|---|
| git | `git status`; `git diff` + `git diff --cached`; `git log --oneline -5` |
| branch | `git diff <base>...HEAD` + `git log <base>..HEAD --oneline` |
| ponto fixo | valida `git rev-parse <ponto>`; `git diff <ponto>...HEAD` + `git log <ponto>..HEAD --oneline` |

**Base do modo branch**, nesta ordem: 2º token do `args`; `git config --get branch.<atual>.base`; upstream (`@{u}`) só se apontar para outra branch; reflog `branch: Created from <base>`. Nunca assumir `main`/`master`. Indeterminável → parar e pedir `/revisao branch <base>`.

- Diff vazio → avisar e parar.
- Diff trivial (só lockfile, gerado, vendored) → `Nenhum achado — diff trivial`.

## 2. MR existente (se houver MR/PR ligada à branch)

Via skill `mr`, somente leitura, só para **entender o pedido e corrigir o código**. A revisão não avalia a MR em si (descrição, título, labels, reviewers, pipeline) — isso é da skill `mr`.

- **Estado:** fechada, mergeada ou já revisada por você sem commit novo depois → avisar e perguntar se segue. Rascunho → seguir normalmente.
- **Comentários existentes:** leia todas as discussões (gerais e de linha), com autor e se estão resolvidas:
  - achado novo igual a comentário já feito → **não repetir**;
  - comentário marcado resolvido → conferir no código atual se foi resolvido de verdade;
  - comentário aberto → conferir se ainda vale.
- **Revisão incremental:** se já revisou antes, revise o diff inteiro, mas destaque o que mudou desde a revisão anterior (`git log <sha-revisado>..HEAD`).

## 3. Preparar o contexto (uma vez)

1. **Guias do repo:** `AGENTS.md`, `CLAUDE.md` e `REVIEW.md` da raiz e de cada pasta de arquivo tocado. Regra só vale para arquivo cujo caminho começa pela pasta do guia. `REVIEW.md` calibra severidade.
2. **Preferências globais do usuário:** `~/.claude/CLAUDE.md` e `~/.codex/AGENTS.md` (se existirem), em especial seções por projeto. Achado só de área declarada descontinuada → menção breve, nunca `bloqueia`/`importante`.
3. **Dor da mudança:** descrição da MR, commits, ticket citado (skill `chamado-tomticket` para `tt-XXXX`) e spec em `docs/`/`openspec/`.
4. **Resumo:** 1-2 frases do que o diff faz.
5. **Tipos tocados:** marque se há frontend (`.js/.ts/.vue/.jsx/.tsx/.css`, templates com JS), manifesto de dependência e regra de negócio/fiscal (pedido, estoque, pagamento, nota, imposto, preço, cadastro). Isso liga as seções condicionais do checklist.
6. **Leitura:** abra por inteiro os arquivos tocados (o diff esconde o método irmão).

## 4. Gates e testes

- Aplicar `gates.md` (gates do código).
- **Rodar a suíte completa** (exceto nível rápido), sempre dentro do container do projeto quando houver. Comando, nesta ordem: `Makefile`, `AGENTS.md`/`CLAUDE.md`/`README.md`, `package.json`, `composer.json`, `pyproject.toml`, `cargo`, `test.sh`. Falha causada pelo diff = achado `bloqueia`. Sem como rodar → `testes não executados — <motivo>`.

## 5. Escolher o nível

Conte as linhas alteradas (`git diff --shortstat`, sem lockfile/gerado) e use as marcas do passo 3.

| Nível | Quando | Como |
|---|---|---|
| **rápido** | `args` = `rapida`/`rápida` | Checklist seções 1 e 2. Sem testes e sem pesquisa online. |
| **pequeno** | ≤50 linhas e não toca regra de negócio/fiscal | Checklist inteiro (condicionais conforme o passo 3). |
| **médio** | 51–300 linhas, ou ≤50 que toca regra | Checklist inteiro, com busca global onde o item pede. |
| **completo** | >300 linhas, ou toca fiscal/pagamento/estoque/permissão | Checklist inteiro + **validador** (passo 7). |

- Você revisa. A única exceção para agent de revisão é a segunda passada (passo 10), quando não sobrou nenhum achado.
- O usuário pode forçar: `/revisao completa ...` ou `/revisao rapida ...`.

## 6. Revisar e pesquisar

1. Percorra `checklist.md` na ordem, contra o diff, anotando achados no formato de lá.
2. Junte as dúvidas que surgirem e pesquise **uma vez cada** (repo, `context7`, internet; fonte primária). Resolveu → achado com fonte ou descarte com motivo. Depende de decisão interna da empresa → fica fora do relatório.
3. Confira você mesmo cada achado no código atual antes de mantê-lo (exceto os que vão ao validador no nível completo).

## 7. Validador (só nível completo)

Lance **um único** validador por passada, com a `Agent` tool (sem fixar modelo ou effort — usa o padrão da sessão), em primeiro plano. Prompt: `Leia <caminho absoluto>/references/validador.md e siga-o.` + a lista de achados `bloqueia`/`importante` (formato do checklist) + o diff (ou o comando para obtê-lo) + a dor da mudança. Não envie os achados `menor`; você mesmo já os conferiu.

- `descartado` → sai do relatório.
- `pergunta` → fica fora do relatório.
- Validador indisponível → não repita a chamada; confira você mesmo cada achado.

## 8. Comentários e incremental

Aplique o que o passo 2 levantou: remova achados repetidos de comentários existentes.

## 9. Filtrar, deduplicar e ordenar

Descarte:
- pré-existente ou fora do diff;
- parece bug mas está correto;
- o que linter/formatador já pega;
- silenciado por `lint-ignore`/`eslint-disable`;
- gosto pessoal sem regra escrita nem item do checklist que o cubra;
- igual a comentário já existente na MR.

**Não** descarte por ser pequeno: achado `menor` confirmado entra.

Mesma causa no mesmo trecho → fica o de maior confiança.

Ordem: `bloqueia` > `importante` > `menor`. Todo achado validado entra, sem teto e sem agrupar à força.

## 10. Segunda passada (se não sobrou nenhum achado)

Depois dos passos 6 a 9, sobrou zero achado (nem `menor`) — porque a primeira passada não achou nada, o validador descartou tudo ou o filtro tirou tudo → lance **um** agent com a `Agent` tool (sem fixar modelo ou effort), em primeiro plano. Não vale para o nível rápido.

Prompt: `Leia <caminho absoluto>/references/segunda-passada.md e siga-o.` + o comando do diff + a dor da mudança + os guias lidos. **Não** diga que nada foi achado nem passe suas conclusões ou os achados descartados — o agent precisa de olhar novo.

- Achados que voltarem: confira cada um no código atual. Mesma causa e mesmo trecho de um achado que você já descartou (validador, filtro ou comentário da MR) → descarte direto, sem revalidar.
- Os realmente novos passam pelos passos 7 a 9 só eles: no nível completo, `bloqueia`/`importante` vão a **um** validador da segunda passada (no máximo 2 validadores na revisão toda).
- Voltou sem achado ou agent indisponível → `Nenhum achado.` Não repita a chamada.

## 11. Entregar

Formato em `saida.md`.

## Regras rígidas

- **Somente leitura:** nunca `Write`/`Edit`, nunca script que altere arquivo, nunca commit, nunca aplicar correção.
- **Nunca ficar com dúvida:** dúvida técnica, de framework, de legislação ou de mercado se resolve pesquisando (repo, docs oficiais, internet). Só decisão interna da empresa vira pergunta.
- **Achado provisório não é comunicado** antes de ser conferido (por você ou pelo validador).
- **Achados fiéis:** nunca dizer que um problema já está corrigido.
- **Nada de Git de escrita:** a revisão nunca faz `commit`, `branch`, `checkout`, `stash`, `rebase` ou `push`, nunca avalia tamanho/mistura do diff nem propõe separar em branches/commits/MRs e nunca cria ou edita MR. Separar e commitar é da skill `commit`; abrir/atualizar MR é da skill `mr`. Se o usuário pedir isso depois, encaminhe para a skill certa.
- **Nada de revisar ou mexer na MR:** nunca gerar achado, sugestão ou pergunta sobre o texto da MR (descrição, título, impacto, rollback) e nunca oferecer comentar, atualizar ou postar na MR. Comentários existentes servem só para apontar o que falta corrigir **no código**. Se o usuário pedir algo na MR, encaminhe para a skill `mr`.
