# Revisão do ello-delivery

Use somente no repositório `ello-delivery`, identificado pelo remoto ou pelos guias do projeto, inclusive em worktrees com outro nome. Estas regras vêm do guia de revisão fornecido pelo usuário. Confira os caminhos e contratos na versão revisada. Para regras que mudaram, siga o guia vigente aplicável ao arquivo. Não estenda essas convenções a outros projetos Laravel ou Ello.

## Antes dos lotes

Aplique a verificação de coesão de `checklist.md` primeiro. Mudança comprovadamente alheia ao pedido é `importante`. Para os demais itens, confira apenas os fluxos afetados.

## Testes e interface

- Em cada método de teste novo ou alterado, verifique os comentários `// Dado`, `// Quando` e `// Então` na ordem do cenário. Use `// E` para continuar uma etapa. Confira português, frase completa terminada em ponto e correspondência com o que o teste faz. Ausência ou descumprimento é `importante`. Cite o método afetado. Não exija a convenção de métodos auxiliares nem de testes intocados.
- Para cada rota nova ou alterada, procure teste de feature que percorra a rota e confira o efeito relevante. Um teste existente pode cobrir a mudança. Verifique os papéis de Admin, Lojista e Cliente e a tentativa de acesso com dados de outra loja quando aplicável.
- Em telas novas ou alteradas, compare com o padrão do `CLAUDE.md` e a referência `resources/views/front/loja/cliente_banido.blade.php`. Relate o desvio demonstrado e a regra correspondente.
- Ignore violações intencionais restritas a dados fictícios. Em `tests/Browser/`, relate apenas falhas graves com evidência direta. Diferencie um defeito no teste de uma falha reproduzível no código de produção.

## Integração e operação

- Para `/api/integracao`, compare parâmetros aceitos, permissões, erros, códigos de resposta e campos retornados com `doc/api/manual-integracao.md`. Confira a rota e o consumidor. Se o manual mudou junto, compare também com a versão anterior.
- Só avisos de pedido usam a conexão `redis`. Confira se os demais jobs continuam em `sync`, inclusive quando herdam a configuração padrão. Para avisos da mesma loja, confira se há um único worker processando a fila e demonstre a possível inversão de ordem antes de apontá-la.
- Em job novo ou alterado, confira o reinício dos workers persistentes no procedimento de deploy. Procure a automação existente antes de afirmar que o reinício falta. Não reinicie serviços durante a análise.
- Para mudanças em `MigrateImagesToPublicDisk`, percorra o procedimento de rollback do `CLAUDE.md` com uma imagem anterior e uma já migrada. Verifique arquivos, referências e leitura pela versão anterior sem executar a migração.

## Filtrar o relatório

Não liste verificações rotineiras do CI nem faça revisão de estilo em `vendor/`, `node_modules/`, `public/build/`, `storage/`, `composer.lock` e `package-lock.json`. Mantenha esses caminhos no inventário para conferir coesão e rastrear efeitos na aplicação. Aponte falhas concretas na origem. Testes que falham por causa da mudança continuam sujeitos a `testes.md`. Preferências de nome, estilo ou refatoração sem impacto nem regra escrita ficam fora do relatório.
