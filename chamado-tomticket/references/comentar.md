# Referência — Comentar Chamado

Passo a passo completo para adicionar comentários/respostas em chamados no TomTicket.

Ver `regras-gerais.md` (regra #2 — nota interna vai em texto puro; resposta pública vai em HTML real) e (regra #1 — confirmação explícita antes de enviar).

Se o usuário anexou um arquivo nesta conversa (ou pedir para incluir um): imagem → ver `imagens.md`; outro tipo de arquivo → ver `anexos.md`. Consultar antes de montar o comentário.

---

## Fluxo

### Passo 1 — Validar Número e Mensagem

O formato esperado é `comentar <número> <mensagem>`.

Extrair o primeiro token numérico como número do chamado. O restante é a mensagem.

Se faltar número:
> "Qual o número do chamado?"

Antes de perguntar em aberto, vasculhar só o trabalho em curso em busca do número:

1. **Candidatos:** a branch atual (`git branch --show-current`) e os subjects/bodies dos commits recentes (`git log --oneline -10`). Só conta como candidato o número em formato explícito de chamado (`tt-N`, `#N`, "chamado N", "ticket N", "ttN") — número solto sem formato (porta, quantidade, trecho de versão) NÃO conta, e marcador vindo só de branch antiga/arquivada NÃO conta.
2. **Zero candidatos:** seguir como "não achou nada" (perguntar em aberto).
3. **Um candidato:** ler o chamado (`ver_chamado`) e só assumir sem perguntar se houver coincidência em termos específicos do assunto com o trabalho (não basta semelhança genérica tipo "erro ao salvar"); sem isso, propor ("O chamado é o #N? `[S]`/`[N]`").
4. **Vários candidatos:** ler cada um (`ver_chamado`), propor a lista ordenada com `[S]`/`[N]`, nunca assumir nenhum direto.
5. **Dúvida ou divergência:** propor em vez de perguntar em aberto; só perguntar em aberto se não achar nada.
6. **Número assumido:** sinalizar na prévia do Passo 5.

Se faltar mensagem:
> "Qual o conteúdo do comentário?"

### Passo 2 — Visibilidade (`interno`)

**Sempre nota interna (`interno=true`), sem perguntar** — mesmo a tool tendo `interno=false` (visível ao cliente) como default técnico. Só usar `interno=false` quando o pedido disser explicitamente que é resposta direta ao cliente (ex.: "responde o cliente dizendo...").

A confirmação de envio do Passo 5 (regra #1 de `regras-gerais.md`) continua existindo normalmente. Nota interna sai sempre em texto puro, sem HTML nem Markdown (ver Passo 7 e `ferramentas.md`).

### Passo 3 — Ler o Chamado Inteiro

Ler o chamado inteiro (`mcp__tomticket__ver_chamado`, com histórico): descrição, respostas, notas internas e anexos. Anotar o que já está escrito, para não repetir nada no comentário (ver Passo 4). Confirmar também se o assunto bate com o pedido: se bater, o número não precisa de confirmação.

### Passo 4 — Melhorar a Mensagem

Com base no contexto do chamado (lido no Passo 3) e na mensagem bruta do usuário, reescrever o comentário de forma profissional e clara, seguindo as diretrizes de `ferramentas.md` **e os itens 3/4 de `regras-gerais.md` (regra #3)** — sem hash de commit, nome de branch, nome de arquivo ou jargão técnico, mesmo quando o usuário mandou a mensagem bruta cheia desses detalhes (ex.: colando a mensagem de commit direto). Se a correção precisa ser explicada, descrever o que muda na tela ou no sistema, em linguagem que a equipe de suporte entende. Nunca repetir o problema: ele já está na descrição do chamado (Passo 3). Em nota interna, escrever em blocos curtos separados por linha em branco, com título de bloco numa linha só terminando em `:` e itens com `- ` (ver `ferramentas.md`).

**Não repetir o que já está no chamado (padrão):** o comentário nunca repete o problema da descrição nem o que já consta em nota ou resposta anterior. Traz só o que é novo: a correção feita (se ainda não consta) e a situação (se mudou). Se o que foi feito já consta numa nota, a skill não repete: avisa o usuário e pergunta se há algo novo para comentar.

**Um chamado, um comentário (padrão):** quando a mensagem bruta citar N commits, branches ou MRs do mesmo chamado, montar **um único comentário consolidado** descrevendo o conjunto do que foi feito — nunca um comentário por commit/branch/MR. A divisão da skill de commit (1 branch = 1 MR = 1 commit) não se transfere para cá. Só montar mais de um comentário se o usuário pedir explicitamente ("dois comentários", "separa em..."). **Tempo verbal pelo estado real:** o padrão é contar o que foi mexido como trabalho feito ainda fora de produção (branches pendentes de merge na main não estão valendo) — sem mencionar que o trabalho foi dividido. Só redigir como "já valendo" se o usuário disser explicitamente que foi para a main/deploy.

**Comentário sobre MRs:** quando o comentário for sobre MRs (links de revisão), buscar os dados no GitLab via MCP — via primária (`mcp__gitlab__list_merge_requests` para listar/buscar, `mcp__gitlab__get_merge_request` para detalhes — título, `web_url`, `source_branch`, `target_branch`, estado) — ou `glab` (CLI do GitLab via Bash) só quando o MCP estiver indisponível; antes de usar o `glab`, validar acesso (`glab auth status` + host/projeto) e parar se deslogado — nunca inventar título/link do histórico da conversa. Listar só MRs abertas (`state=opened`), escopadas ao projeto do trabalho atual (remote/repo atual), mais os ancestrais concluídos necessários à cadeia — base já merged aparece como nó concluído, nunca some para não orfanar a cadeia — e montar a ordem de dependência ligando os elos (`source_branch` de uma = `target_branch` da seguinte) a partir da main; títulos vêm como estão das MRs, sem reescrever. Antes de montar, vincular cada MR ao chamado pela marca do chamado nas branches/commits das MRs (`tt-N`), além do número (regra do Passo 1); se divergir, parar e perguntar. Formato: linha de apresentação ("Seguem os MRs referentes a este chamado, aguardando revisão:") + árvore em ordem de dependência a partir da main — manter os conectores `|--` que mostram qual MR depende de qual, nunca lista simples — com o título de cada MR seguido, na linha de baixo, da URL crua. Em resposta pública (`interno=false`), o título vira link no HTML (`<a>`, ver exemplo). Entre uma branch e outra, uma linha só com o prefixo da próxima (`|`, `|  |`, `|  |  |`, sem `--` nem título), para manter o tronco visível. Exemplo (prévia e nota interna, texto puro):
```
Seguem os MRs referentes a este chamado, aguardando revisão:

main
|-- feat(base): cria estrutura de pedidos
|  https://gitlab.exemplo.com/grupo/repo/-/merge_requests/11
|  |
|  |-- feat(pedidos): salva valor acima de R$ 1.000
|  |  https://gitlab.exemplo.com/grupo/repo/-/merge_requests/12
|  |  |
|  |  |-- fix(pedidos): ajusta mensagem de erro
|  |  |  https://gitlab.exemplo.com/grupo/repo/-/merge_requests/13
|  |  |
|  |  |-- test(pedidos): cobre valores limite
|  |  |  https://gitlab.exemplo.com/grupo/repo/-/merge_requests/14
|  |
|  |-- feat(entregas): mostra status do pedido
|  |  https://gitlab.exemplo.com/grupo/repo/-/merge_requests/15
|  |  |
|  |  |-- chore(entregas): ajusta texto da tela
|  |  |  https://gitlab.exemplo.com/grupo/repo/-/merge_requests/16
|
|-- docs(base): atualiza guia de pedidos
|  https://gitlab.exemplo.com/grupo/repo/-/merge_requests/17
```
(Nota interna: o envio é exatamente este texto, sem HTML. Só em resposta pública (`interno=false`), cada título vira `<a target="_blank" href="url">Título</a>` em lista aninhada — exemplo de 2 níveis:)
```html
<ul>
  <li>main
    <ul>
      <li><a target="_blank" href="https://gitlab.exemplo.com/grupo/repo/-/merge_requests/1">feat(base): cria estrutura</a>
        <ul>
          <li><a target="_blank" href="https://gitlab.exemplo.com/grupo/repo/-/merge_requests/2">feat(meio): usa a base</a></li>
        </ul>
      </li>
    </ul>
  </li>
</ul>
```

#### Escopo e status ao comentar MRs

O comentário de MR traz só a linha de apresentação e a árvore: não repete problema nem o resumo do trabalho, que já estão no chamado. Se a mesma árvore já foi postada e nada mudou, a skill avisa em vez de repetir.

O status não muda sozinho. Se o status atual não for `Aguardando revisão` e há MR aberta, a prévia sugere a troca para `Aguardando revisão` (`alterar_status_chamado`, aceita nome parcial ou ID) como item da lista de perguntas do Passo 5, com padrão **manter** se não houver resposta. Se o status já for `Aguardando revisão`, a prévia só informa isso e sugere manter. Sem `[S]`, nada executa.

### Caso simples — uma MR do trabalho atual

Quando o usuário pedir para comentar/enviar "a MR" no chamado sem informar número nem mensagem (ex.: "comentar MR no chamado", "manda a MR pro chamado"), interpretar como **fluxo comentar** com a mensagem no formato padrão do "Comentário sobre MRs" acima (linha de apresentação + árvore a partir da main, mesmo com 1 MR só). Não perguntar em aberto o número ou o conteúdo antes de tentar resolver pelo contexto.

1. **Resolver o chamado** pelo Passo 1: buscar marcador explícito (`tt-N`, `#N`, "chamado N", "ticket N" ou `ttN`) na branch atual e nos commits recentes do trabalho atual. Valem as regras de coincidência, múltiplos candidatos e confirmação; sem candidato, perguntar o número.
2. **Resolver a MR** no GitLab, no projeto e na branch atuais: listar as MRs abertas da branch atual e confirmar que são do trabalho/chamado identificado. Via MCP; se indisponível, seguir o fallback `glab` do "Comentário sobre MRs". Sem uma única MR aberta identificável, perguntar o link da MR.
3. Montar o comentário no formato do "Comentário sobre MRs": linha "Seguem os MRs referentes a este chamado, aguardando revisão:" + árvore com a MR (título como está na MR, sem reescrever). Na prévia e em nota interna, árvore em texto com `|--` (ver exemplo em "Comentário sobre MRs"); só em resposta pública (`interno=false`), `<a>` em lista aninhada. Com 1 MR só, a árvore tem um nível.
4. Manter o Passo 5: exibir a prévia, sinalizar número autodetectado quando for o caso e pedir confirmação explícita antes de enviar. Enviar como nota interna (`interno=true`), conforme o Passo 2.

### Passo 5 — Exibir Prévia para Aprovação

Mostrar ao usuário o comentário melhorado **em texto legível**. Em nota interna (padrão), a prévia é o próprio texto que vai no envio, sem conversão. Em resposta pública (`interno=false`), a prévia é em Markdown legível e o envio é HTML (ver `ferramentas.md`).

Exiba a prévia como texto normal do chat (nunca dentro de `question` ou bloco de ferramenta — não fica legível), bem separada do pedido de confirmação. Em resposta pública, converter o HTML para Markdown conforme as regras abaixo.

```
Comentário no chamado #[número] (Nota interna, sempre)

[Comentário renderizado em markdown/texto — sem tags HTML]

```
Se o número foi assumido pela detecção automática do Passo 1 (não digitado pelo usuário), sinalizar na prévia — ex. linha extra "número detectado das branches/commits — confirme que é este chamado" — em vez de exibi-lo como se tivesse sido digitado. Só quando assumido, não quando digitado.

Perguntas no fim da prévia (status, MR a incluir, título), numa lista só, cada uma com o padrão de quem não responde.

> "Responda `[S] Sim` para enviar, `[N] Cancelar` ou diga o que muda."

Número autodetectado: se o assunto bater com o chamado, a prévia mostra o número e o assunto e não pergunta. Se não bater, o número vira item da lista de perguntas. Número digitado não é perguntado.

- **S:** avançar para o Passo 6 (validar HTML) e depois Passo 7
- **N:** cancelar sem enviar nada
- **E:** perguntar o que ajustar (mensagem e/ou número), coletar o novo valor e voltar ao Passo 4 (mensagem) ou ao Passo 1 (número), reexibindo a prévia em seguida

**Regras de conversão HTML → Markdown para a prévia (só resposta pública, `interno=false`):**
- `<h4>` → `### ` ou **negrito**
- `<ul>/<li>` → `- item`
- `<ol>/<li>` → `1. item`
- `<strong>` → `**negrito**`
- `<code>/<pre>` → `` `código` `` / ``` ```código``` ```
- `<span style="color: ...">` → manter texto sem a cor
- `<p>` → parágrafo
- `<blockquote>` → `> citação`
- `<hr>` → `---`
- `<table>` de galeria de imagens (ver `../templates/galeria-imagens.md`) → lista numerada, uma linha por imagem, com breve descrição do que ela mostra (nunca colar a tabela/HTML na prévia)
- `<br>` → quebra de linha
- `<a target="_blank" href="url">Título</a>` → `[Título](url)`
- lista aninhada de MRs (`<ul>` dentro de `<li>`) → árvore de `|--` na prévia (ver exemplo em "Comentário sobre MRs")

### Passo 6 — Validar formato (obrigatório, antes de enviar)

Aplicar a checklist de `checklist-html.md` sobre o texto montado: a seção de nota interna (texto puro) quando `interno=true`, ou a de resposta pública (HTML) quando `interno=false`. Obrigatório, não pode ser pulado.

### Passo 7 — Enviar

Enviar o comentário no formato definido pelo `interno` do Passo 2:

- `interno=true` (nota interna, padrão): **texto puro**, sem tags e sem Markdown. Quebras de linha e linha em branco entre blocos são preservadas (`ferramentas.md`, seção "Nota interna = texto puro").
- `interno=false` (resposta pública): **HTML real**, seguindo `ferramentas.md`.


```
mcp__tomticket__comentar_chamado(numero="<número>", mensagem="<texto puro (interno=true) ou HTML (interno=false)>", interno=<true|false, do Passo 2>)
```

Confirmar ao usuário: "Comentário adicionado ao chamado #[número] com sucesso."

---

## Notas

- Comentários saem sempre como nota interna (`interno=true`) — ver Passo 2; a confirmação de envio (Passo 5) continua obrigatória — ver regra #1 de `regras-gerais.md`
- Nota interna nunca leva HTML nem Markdown: texto puro, blocos separados por linha em branco e árvore com `|--` (`ferramentas.md`)
