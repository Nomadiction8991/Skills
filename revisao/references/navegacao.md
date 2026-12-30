# Navegar sem ler tudo

Use o **Serena**, obrigatório conforme `requisitos.md`. Git e busca textual complementam. Confirme sempre no código da camada revisada.

## Serena

É a ferramenta principal para navegar no código. Use à vontade para visão geral de símbolos, definições, implementações e referências, em vez de abrir arquivos inteiros.

- Só ferramentas de leitura. Nunca edite, renomeie, execute comandos, grave memórias ou faça onboarding.
- Confira se o projeto ativo é a raiz do worktree revisado. Se não for, o coordenador ativa conforme `requisitos.md`. O revisor independente avisa e não altera.
- Ele lê o disco. Para stage, commit ou base, use `git show` ou `git diff`.

## Context7

Use quando um achado depender do comportamento de uma biblioteca. Confira a versão no lockfile. É um serviço externo: pergunte só pela biblioteca e pelo recurso, sem código, dados do chamado, nomes de clientes ou segredos.

## Limite

Ausência de resultado não prova código morto. Para assinatura alterada ou alegação de falta de uso, faça busca textual global e confira rotas, eventos, templates e chamadas dinâmicas.

## Graphify, só reserva

Não consulte por padrão. Use apenas se o Serena não resolver uma ligação e se já existir `graphify-out/`. Faça uma consulta pequena, pelo MCP ou por `graphify query "<símbolo>" --depth 1 --budget 600`.

**Manter atualizado:** só o coordenador, depois de registrar o resultado (passo 7 de `fluxo.md`). Rode `graphify update .` na raiz se tudo isto for verdade:

- `graphify-out/` já existe e a CLI está instalada. Não crie nem instale.
- `git check-ignore -q graphify-out` confirma que o Git ignora a pasta, e `git ls-files graphify-out` não lista nada. Se for versionada, não atualize: o índice entraria na entrega.
- `graphify --help` mostra que `update` só relê o código, sem chamar modelo ou API paga.

Falha não afeta a revisão e não entra no relatório.
