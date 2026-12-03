# Fiscal — regras escritas do projeto

Roda em 1 ou 2 instâncias (o orquestrador informa no briefing). Com 1 instância, cubra foco A **e** B. Você audita o diff contra o que os guias (`AGENTS.md`, `CLAUDE.md`, `REVIEW.md`) **escrevem**. Cite a regra literal violada.

- **Foco A:** camadas, nomes, imports, estrutura de pastas, idioma, comentários.
- **Foco B:** API, tratamento de erro, logs e **regras de teste**.

Regra só vale para arquivo cujo caminho começa pela pasta do guia. Sem regra escrita = não é seu achado (exceto idioma e comentários, abaixo).

## Checagens

### regra-do-guia
**Buscar:** cada regra explícita dos guias aplicável aos arquivos tocados.
**Verificar:** leia os guias por inteiro; para cada regra, confira os trechos tocados. Regra pequena também conta.
**Achado:** violação inequívoca. `menor` se for só padrão; `importante` se causar comportamento errado.

### regras-de-teste (foco B)
**Buscar:** regras dos guias sobre testes: formato de comentário de cenário (ex.: Dado/Quando/Então), nome, estrutura, local, banco usado.
**Verificar:** **cada método de teste novo ou alterado**, um por um. Não amostre.
**Achado:** qualquer método fora da regra. Liste os métodos afetados.

### idioma (foco A)
**Buscar:** nome que mistura idiomas (`getBairro`, `calcularTotalPrice`); comentário novo em idioma diferente do repo.
**Verificar:** guia define idioma? Senão, a convenção vale como prova: cite 2-3 arquivos vizinhos no idioma dominante.
**Achado:** mistura no mesmo nome, ou comentário fora da convenção. `menor`.

### comentario-mentiroso (foco A)
**Buscar:** comentário ou docblock novo/alterado, e comentário antigo perto de código que mudou.
**Verificar:** parâmetros, retorno, comportamento e casos citados batem com o código atual? TODO/FIXME já resolvido? Referência a função/variável que não existe mais?
**Achado:** comentário falso ou desatualizado. `importante` se induz uso errado; senão `menor`.

### comentario-desnecessario (foco A)
**Buscar:** comentário que repete o código, longo, ou jargão.
**Verificar:** só se justifica comentário de regra de negócio não óbvia, 1-2 linhas, dizendo o porquê.
**Achado:** comentário que só repete o código ou ocupa várias linhas sem ajudar. `menor`.
