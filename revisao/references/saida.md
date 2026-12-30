# Formato do relatório

A resposta final é um único bloco ` ```markdown `, em PT-BR, sem texto antes ou depois. Linhas de até 70 caracteres. Sem emojis, tabelas, elogios, resumo das etapas, contagens ou suspeitas descartadas.

## Achado

```markdown
### 1. Cancelar duas vezes devolve o estoque em dobro — importante

Se a confirmação demorar e o cancelamento for repetido, a loja
pode vender unidades que já não tem. O saldo deve voltar uma vez.

Como corrigir: devolver apenas as unidades ainda pendentes.

Onde: cancelamento do pedido
  `src/Pedido.php:42`
```

- Escreva para quem não conhece o código: o que acontece, quando, por que é problema e o resultado certo, em 2 ou 3 frases. Caminho, linha e nome técnico só em `Onde`.
- Use os nomes de sistemas e telas dos guias do projeto.
- Ordem: `bloqueia`, `importante`, `menor`. Entram todos os confirmados, um por causa, sem limite.
- Antes do travessão, acrescente `(ainda pendente)` ao que já foi relatado e continua, com o formato completo, ou `(já existia)` ao problema anterior à mudança.
- Problema só no stage ou no commit: diga em `Onde`.
- Achado de pesquisa: linha `Fonte:` com a URL depois de `Como corrigir`.
- Credencial exposta: nunca mostre o valor.
- Assuntos misturados: um achado só. Em `Como corrigir`, liste cada assunto com a branch de destino, existente ou nova, e a pilha, como `main > A > B`. Termine com `Peça /commit separar para dividir`.
- Resolvidos, refutados e fora do escopo não aparecem. Não diga que algo já foi corrigido.

## Avisos

Uma frase simples no topo do bloco, só quando se aplicar:

- `Não conferi se a mudança faz o que foi pedido: não achei MR, chamado ou documento descrevendo o pedido.`
- `Rodei os testes de <grupo>.`, `Rodei todos os testes.` ou `Aproveitei a aprovação anterior dos testes.`
- `Não rodei os testes: <motivo simples>.`
- `Correção de relatório anterior: <o que mudou>.`
- `Outra branch mexe no mesmo assunto: <branch e objetivo>.` Diga se é pai, filha ou irmã desta.
- `Organizei a pilha no Orca: main > <A> > <B>.` ou o que falta para isso, como um commit no pai.
- `Limpei <branches, worktrees e containers> que já estavam integrados.` com o SHA curto, ou os arquivos sem commit que fizeram manter. Terminal aberto e arquivo ignorado não são motivo.
- `Desativei uma skill sua chamada code-review, que tomava o lugar da interna do Claude. Ela está guardada em <caminho>.`
- O que não foi possível consultar, como a MR ou a base atualizada.

## Entre rodadas

Etapa limpa não é resposta final. Escreva só uma linha, fora do bloco, e continue:

- `Contexto sem achados. Iniciando a revisão independente.`
- `Independente sem achados. Iniciando a etapa final com o Claude.`

Na página do ai-memory, grave `Etapa <nome> concluída sem achados.` com os avisos da rodada. No bloco final, junte os avisos de todas as rodadas, sem repetir.

## Fechamento

| Situação | Texto |
|---|---|
| As três etapas limpas | `Nenhum achado.` |
| Falta ai-memory ou Serena | O bloco de `requisitos.md`, sozinho |
| Revisor do Orca trabalhando | `Revisão pendente — aguardando o revisor pelo Orca.` |
| Faltou cobertura, acesso ou teste | `Revisão incompleta — <etapa, o que faltou e por quê>.` com os achados já validados |

Com qualquer achado, termine nos achados.
