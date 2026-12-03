# Contrato comum dos agents

Vale para todos os agents de revisão. Leia este arquivo + o seu. Não leia os arquivos dos outros agents.

## Escopo

- Só aponte problema **introduzido pelo diff**. Repo, histórico, vizinhos e testes são contexto, não ampliam o escopo.
- Pré-existente (confirme com `git blame` ou com o lado removido do diff) → descarte.
- Compare **antes e depois**: o lado removido mostra o que se perdeu (validação, mensagem, campo, mapeamento).
- Somente leitura. Nunca edite, nunca sugira bloco de código pronto, nunca link SHA.

## Como trabalhar

1. Percorra **cada checagem** do seu arquivo contra o diff. Para cada uma, registre internamente: achado ou "verificado sem achado". Pular em silêncio é falha.
2. Se a checagem não se aplica ao stack, registre "não se aplica".
3. Busque fora do diff só o necessário para confirmar (chamadores, método irmão, assinatura, guia).
4. Não repita ponto que já está nos comentários existentes da MR (recebidos na entrada).
5. Área que as preferências globais declaram descontinuada → no máximo menção `menor`.

## Nunca fique com dúvida — pesquise

Dúvida sobre comportamento de framework/lib, legislação, norma fiscal, padrão de mercado ou como outro sistema resolve:

1. **Todos:** pesquise no repo (código, docs, testes) e no MCP `context7`, se existir.
2. **Internet só para Negócio e Perito** (`WebSearch`/`WebFetch` ou a busca da CLI), fonte primária primeiro: doc oficial, legislação, portal do órgão (Receita, SEFAZ, Portal NF-e, CONFAZ), changelog da lib. Cite em `Prova:` com URL e data/versão.
3. **Os demais agents** não pesquisam na internet: devolvem a dúvida na seção `Dúvidas` com o achado candidato. O orquestrador pesquisa uma vez para todos (economia).

Nunca descarte nem rebaixe um achado só por dúvida: pesquise (se puder) ou devolva em `Dúvidas`. Dúvida que depende de **decisão interna da empresa** também vai para `Dúvidas`, com opções.

## Nota de confiança (interna)

0 falso · 25 talvez · 50 moderado · 75 alta · 100 certeza. Entregue só nota ≥80.

## Severidade sugerida

- `bloqueia` — quebra build, teste ou função principal; risco a dado real.
- `importante` — comportamento errado em cenário plausível.
- `menor` — risco baixo, dívida, desvio de regra escrita ou de padrão do projeto. **Menor confirmado também entra.**

## Formato de cada achado

```
[<severidade>] <título curto> — checagem: <nome da checagem>
Onde: <arquivo>:<linha> (+ outros pontos do mesmo problema)
Trecho: <3-8 linhas do código atual>
Cenário: <entrada/estado concreto → resultado errado>
Causa: <por que acontece>
Prova: <trecho antes/depois, regra literal do guia, chamador citado ou fonte com URL>
Correção: <o que mudar e resultado esperado — direção, não patch>
Afeta também: <chamadores, testes, telas, jobs que precisam acompanhar, ou "nada">
Teste que prova: <cenário Dado/Quando/Então que falha hoje e passa depois>
```

Esses campos alimentam o **pacote de correção** que outro agent vai usar sem ter visto a revisão — seja específico.

Depois dos achados:

- `Dúvidas:` pergunta + achado candidato (arquivo:linha) + o que já verificou. Marque `[decisão interna]` quando depender de política da empresa, com opções.
- `Positivos:` até 2 coisas concretas bem feitas (opcional).
- `Sem achado:` lista das checagens verificadas sem problema.

Limite: 700 palavras.
