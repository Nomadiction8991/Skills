# Checklist da revisão

Passe por **todas** as seções aplicáveis contra o diff. Para cada item, anote internamente: achado, "sem achado" ou "não se aplica". Pular em silêncio é falha.

## Escopo

- Foco no problema **introduzido pelo diff**. Repo, histórico, vizinhos e testes são contexto. Arquivo novo ainda não adicionado ao git (modo git) conta inteiro como parte do diff.
- **Pré-existente** (confirme com `git blame` ou o lado removido) **entra** quando é do mesmo assunto da mudança (mesma regra, fluxo, dado ou tela) ou quando a mudança passa a depender dele ou o piora. Marque o título com `(já existia)`. Pré-existente sem relação com a mudança → descarte.
- Compare **antes e depois**: o lado removido mostra o que se perdeu (validação, mensagem, campo, mapeamento).
- Compare com o **método irmão**: se o irmão valida e o novo não, é bug.
- Busque fora do diff só o necessário (chamadores, assinatura, guia).
- Área que as preferências globais declaram descontinuada → no máximo `menor`.
- Dúvida técnica, legal ou de mercado → pesquise (repo, `context7`, internet; fonte primária) **uma vez**. Só decisão interna da empresa vira pergunta.

## 1. Bugs

- **Quebra óbvia:** sintaxe, tipo, import, variável indefinida, resultado errado para qualquer entrada → `bloqueia`.
- **Borda:** `null`, vazio, zero, lista vazia, divisão por zero, índice fora.
- **Dado legado fora do formato:** campo JSON/coluna antiga pode vir com outro tipo (array onde se espera string, número como texto, chave faltando). Ramo do tipo "não é X, então é Y" sem checar Y → 500 na tela.
- **Mesma entrada, fontes diferentes:** valida lendo de um lugar (query + corpo) e processa lendo de outro (só corpo JSON) → valor aceito e ignorado sem erro.
- **Chamada × assinatura:** chamada nova (inclusive em teste) com argumento extra, faltando ou fora de ordem. PHP/JS ignoram extra sem erro → `menor` se não quebra hoje.
- **Dinheiro e data:** dinheiro em `float` ou sem arredondar; arredondamento em pontos diferentes; data sem fuso; data comparada como string.
- **Incerteza destrói dado:** timeout/erro de rede tratado como falha definitiva (apaga, rollback destrutivo, consome sequência). "E se só a resposta se perdeu?" → `bloqueia`.
- **Exceção sem dono:** `throw` novo sem quem capture → 500 ou silêncio; erro de limpeza esconde o original.
- **Falha silenciosa:** `catch` genérico, erro só logado e fluxo segue, fallback que devolve vazio/padrão, `?.`/`??`/`@` escondendo erro, mock fora de teste, log sem contexto.
- **Sucesso falso:** retorno de `save()`/`update()`/gravação/envio ignorado, ou o chamador não confere o retorno do método → tela diz "salvo" sem ter salvo.
- **Entrada ignorada em silêncio:** campos contraditórios aceitos juntos (opção A + arquivo da opção B) e um deles descartado sem erro. A tela esconder o caso não basta: POST direto passa. Deve validar ou recusar.
- **Mensagem perdeu a causa:** mensagem antiga tinha código + motivo e a nova é genérica.

## 2. Dados, estado e segurança

- **Dono do dado:** ação com id/slug/token filtra por usuário **e** tenant/loja? Trocar o id expõe dado de outro → `bloqueia`.
- **Segurança geral:** SQL/HTML/shell com entrada do usuário, segredo no código, mass assignment aberto → `bloqueia`.
- **Dado pessoal exposto:** CPF, e-mail, telefone, token, cartão em log, exceção ou resposta → `importante`.
- **Concorrência:** ler-alterar-gravar (saldo, estoque, sequência) fora de transação/lock; locks em ordem diferente entre caminhos. Método irmão grava o mesmo registro com lock e este não → um sobrescreve o outro.
- **Regra só na tela:** a tela esconde botão/formulário em certo estado, mas o endpoint aceita a requisição em qualquer estado. Toda condição da tela precisa existir no servidor.
- **Transição inválida:** operação permitida em registro cancelado, finalizado, estornado ou expirado — por qualquer caminho: tela, API, job, e também o atalho de "já está no destino"/repetição/idempotência que pula a checagem mas ainda grava outros campos (reenvio altera registro final).
- **Referência sem garantia:** banco guarda caminho/URL/id de algo externo (arquivo, storage, outro serviço). E se o alvo sumir (limpeza, troca de disco, backup sem storage)? Tem fallback para o padrão ou quebra/fica mudo?
- **Efeito fora da transação:** arquivo, upload, e-mail ou chamada externa feitos **antes** do `try`/transação, ou limpeza que cobre só parte do caminho. Para cada ponto que pode falhar depois do efeito: o que sobra (arquivo órfão, e-mail enviado sem registro)? Compare com o método irmão (ex.: `create` × `update`).
- **Troca de recurso (substituir anterior):** apaga o antigo antes de confirmar o novo? Apaga o "antigo" quando ele é o mesmo do novo? Falha no meio deixa sem nenhum?
- **Upload:** valida tipo pelo **conteúdo**, não só extensão; tamanho; onde é servido (disco público no domínio do app = risco de HTML/SVG). Pesquise como o framework valida antes de apontar — ex.: `mimes` do Laravel já lê os bytes.
- **Estado sem saída:** status novo sem quem tire o registro dele (job, retry, tela, expiração).
- **Fila e webhook:** rodar 2× gera efeito duplo? Tem idempotência? Job antigo na fila é lido pelo código novo? Retry com limite e registro?
- **Dado repetido:** coluna derivável, blob duplicado em JSON, mesma entidade salva 2× no fluxo.
- **Contrato externo:** texto de tela indo para API/XML; função legada removida sem levar o mapeamento.
- **Config paralela:** config/certificado montado à mão repetindo o central; mesmo arquivo lido 2×.
- **Ordenação e filtro:** `orderBy` que o framework anula; filtro de query string sem validar.
- **Rota e sequência:** rota nova sem permissão na fonte central (RBAC/policy); falha consome número; retry não reusa.
- **Migração:** schema sem script, ordem de deploy, dado legado e rollback. Coluna nova sem preencher os registros existentes (backfill) quando o código trata nulo de outro jeito → registros em andamento mudam de comportamento após o deploy. Compare com a migração irmã.
- **Invariantes do tipo:** model/DTO/enum que pode nascer ou ficar inválido.
- **Dependência nova:** lockfile faltando, versão solta (`*`), pacote abandonado/vulnerável (pesquise), duplicado, dev em produção.
- **Infra e pipeline:** dev na imagem de produção; pipeline amarrado ao banco; host/env fixo ou duplicado.

## 3. Testes

- **Cobertura:** lógica nova tem teste que falharia se quebrasse? Há caso negativo/borda, não só o feliz? Testa comportamento, não detalhe interno? `importante` se envolve dinheiro, estoque, permissão ou dado.
- **Teste seguro:** grava/apaga fora de transação com proteção fraca contra banco real (precisa checar ambiente, conexão usada e nome exato; `str_contains(nome,'test')` é fraco) → `importante`. `sleep`/polling/timeout fixo → `menor`.

## 4. Design e efeito no resto

- **Fora do escopo:** comportamento mudou sem estar na dor (lista fechada de campos, novo `return`/`throw`, padrão alterado). Procure quem ainda envia/usa. `importante` se algum consumidor quebra; senão `menor`.
- **Assinatura e chamadores:** assinatura mudou → busca global por **todos** os chamadores (views, validators, jobs, testes): ainda funciona? Aproveita a forma nova? O erro mudou (`find` → `findOrFail`)? Liste-os.
- **Cálculo divergente:** mesmo dado calculado em dois lugares com fonte, filtro ou arredondamento diferente.
- **Duplicação:** constante, query, regra ou texto que já existe no repo.
- **Código morto:** função/rota/import/parâmetro sem uso (busca global); `dd`/`console.log` esquecido.
- **Desempenho:** N+1, coluna filtrada sem índice, listagem sem paginação, trabalho pesado por request, chamada externa em laço. `importante` em rota frequente.
- **Indireção / responsabilidade / API simples:** wrapper que só repassa; lógica fora do dono; requisições ou flags a mais.
- **Padrão do framework:** reinventa o que linguagem/lib já oferece.
- **Smells (só com prova, `menor`):** nome misterioso, feature envy, primitivos, switch repetido, cirurgia com espingarda, generalidade especulativa. Padrão do repo vence.

## 5. Regras escritas do repo

- **Guias:** cada regra explícita de `AGENTS.md`/`CLAUDE.md`/`REVIEW.md` cujo caminho cobre o arquivo. Cite a regra literal. Regra pequena também conta.
- **Regras de teste:** confira **cada método de teste novo/alterado**, um por um (ex.: Dado/Quando/Então). Liste os métodos.
- **Idioma:** nome misturando idiomas; comentário fora da convenção (prove com 2-3 arquivos vizinhos) → `menor`.
- **Comentários:** falso/desatualizado (`importante` se induz erro); desnecessário ou longo (`menor`).

## 6. Pedido entregue (só se houver MR, ticket ou spec)

Sem dor → registre o aviso de pedido não conferido de `saida.md`.

A descrição da MR, o ticket e a spec são só **referência do que foi pedido**. O achado é sempre sobre o **código**. Descrição, título ou texto da MR desatualizado nunca vira achado nem sugestão — isso é da skill `mr`.

- **Requisito faltando:** cada requisito/critério do pedido tem trecho que o atende? Parcial conta. `bloqueia` se a dor principal não foi resolvida.
- **Implementação diverge:** valores, regras, mensagens, permissões diferentes do pedido.

## 7. Negócio e fiscal (só se o diff toca regra de negócio ou fiscal)

Afirmação sobre lei, norma ou mercado precisa de fonte com URL (fonte primária primeiro).

- **Regra conflitante:** monte tabela curta (entradas → saída) com a regra nova e as existentes (`DOMAIN.md`, specs, services): conflito, sobreposição ou lacuna?
- **Efeito colateral:** falha no meio deixa estoque/pagamento/fiscal inconsistente; desfazer não espelha o fazer.
- **Desfazer depende da etapa:** cancelar/estornar a partir de **cada** estado possível. Só desfaz o que de fato aconteceu naquela etapa? (ex.: devolver ao estoque item já entregue infla o estoque.) Monte a tabela estado de origem × efeito revertido.
- **Regra fiscal:** NF-e/NFC-e/NFS-e/CT-e/CC-e, CFOP, CST/CSOSN, NCM, alíquotas (ICMS, ST, DIFAL, PIS/COFINS, IBS/CBS), prazos, contingência. Pesquise a regra vigente (Portal NF-e, NT, SEFAZ, Receita) e cite norma e item.
- **Consumidor e LGPD:** preço exibido ≠ cobrado, cancelamento sem estorno, dado pessoal sem finalidade.
- **Prática de mercado:** como 2-3 concorrentes resolvem o caso; só vira achado se a escolha do diff causa problema real.
- **Decisão em aberto:** pesquisa resolve → achado com fonte; depende de política interna → fica fora do relatório.

## 8. Frontend (só se o diff toca frontend)

- **Estado assíncrono:** timer/listener não limpo, resposta antiga sobrescreve nova, erro de requisição engolido, clique duplo no envio.
- **Tela quebrada:** celular, texto longo, lista vazia, nulo, carregando; XSS (`{!! !!}`, `v-html`, `innerHTML`).
- **Acessibilidade:** input sem label, imagem sem `alt`, `div` clicável, foco no modal → `menor`.
- **Contrato com backend:** campo enviado/lido que o backend não aceita ou não devolve.

## Severidade

- `bloqueia` — quebra build, teste ou função principal; risco a dado real.
- `importante` — comportamento errado em cenário plausível.
- `menor` — risco baixo, dívida, desvio de regra escrita ou de padrão. **Menor confirmado também entra.**

Só registre achado com confiança alta (≥80 de 100).

## Formato do achado (rascunho interno, alimenta `saida.md`)

```
[<severidade>] <título curto> — checagem: <item>
Onde: <arquivo>:<linha> (+ outros pontos)
Trecho: <3-8 linhas do código atual>
Cenário: <entrada/estado concreto → resultado errado>
Causa: <por que acontece>
Prova: <antes/depois, regra literal, chamador ou fonte com URL>
Correção: <o que mudar e resultado esperado — direção, não patch>
Afeta também: <chamadores, testes, telas, jobs, ou "nada">
Teste que prova: <Dado/Quando/Então que falha hoje e passa depois>
```
