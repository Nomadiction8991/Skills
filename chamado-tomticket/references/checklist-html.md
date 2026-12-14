# Referência — Checklist de Validação HTML (compartilhado)

Checklist obrigatória antes de qualquer chamada de escrita (`criar_chamado`, `editar_chamado`, `comentar_chamado`, `transferir_chamado`) que envie `mensagem`. Não pode ser pulada, mesmo quando o conteúdo textual já foi validado antes (ver `regras-gerais.md`, regra #2). Formato errado não dá erro de API — o chamado é criado/editado/comentado "com sucesso", e o problema só aparece se alguém abrir o chamado no navegador.

Antes de enviar, conferir o formato conforme o destino da mensagem.

**Nota interna (`comentar_chamado` com `interno=true`) — texto puro:**

- [ ] Nenhuma tag HTML (`<p>`, `<br>`, `<ul>`, `<a>`, `<span>`, `<img>`) — a caixa de nota interna mostra as tags literalmente
- [ ] Nenhum Markdown: sem `**`, `#`, crase ou `[texto](url)`. Hífen só como item de lista
- [ ] Nenhuma entidade HTML (`&nbsp;`, `&amp;`, `&quot;`) — escrever o caractere direto
- [ ] Blocos separados por linha em branco; título de bloco numa linha só, terminando em `:`
- [ ] Árvore de dependência (MRs) só com `|` e `--`, sem recuo de espaços; entre branches, linha de separação só com o prefixo `|` da próxima (ver `comentar.md`)
- [ ] Nenhum `<img>` — imagem só como anexo, com frase no texto (ver `imagens.md`)

**Resposta pública (`comentar_chamado` com `interno=false`) e corpo de `criar_chamado`/`editar_chamado` — HTML real:**

- [ ] `mensagem` é HTML de verdade — nenhuma linha tipo `"Descrição\n..."` ou `"Passos para Reproduzir\n1. ..."` em texto puro
- [ ] Nenhum `<h4>`/heading com `style` direto (sempre `<span>` interno) — só se aplica quando houver heading no conteúdo
- [ ] Nenhum asterisco de Markdown (`**`, `-`, `1.`) sobrou dentro do HTML — o Markdown do preview é só visual, não vai para a API

**Mensagem de `transferir_chamado`:** texto puro, um parágrafo curto, sem quebra de linha e sem tags — vale nos dois casos, porque a tool não tem `interno`.

Se qualquer item falhar, corrigir antes de prosseguir — não enviar e corrigir depois.

**Adicional só para `criar_chamado`/`editar_chamado`** (corpo estruturado pelo template, não se aplica a comentário/transferência):

- [ ] Estrutura idêntica à Seção 2 (Payload HTML) de `../templates/chamado.md` — nenhuma seção reescrita fora do padrão
- [ ] Seções não aplicáveis (ex.: Passos para Reproduzir, rótulo ad-hoc) foram **omitidas por inteiro**, não deixadas com "Não aplicável" dentro do HTML
