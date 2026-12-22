# Formato de saída

Responda em PT-BR. Entregue só os achados, em linguagem que qualquer leigo entende, dentro de um bloco que cabe na tela.

## Regras gerais

- **Só achados.** Nada de cabeçalho, veredicto, resumo, pontos positivos, perguntas para o time, transcrições de comentários ou pacote de correção. As exceções estão em "Avisos".
- **Tudo dentro de um bloco ` ```markdown `.** O bloco mostra cor e separa o relatório da conversa.
- **Quebra de linha manual.** Cada linha tem no máximo cerca de 70 caracteres, quebrada entre palavras. O bloco não quebra sozinho; linha longa some à direita.
- **Linguagem simples e resumida.** Escreva para quem não conhece o código: o que acontece, com palavras do dia a dia. Título, explicação e "Como corrigir" não levam nome de função, variável, endpoint, formato de dados, SHA ou número de linha.
- **Nome de sistema e de canal:** use os termos que os guias do repo usam (`AGENTS.md`, `CLAUDE.md`, `README.md`). Sem termo no guia, descreva pelo papel, sem sigla.
- **Único lugar com caminho e linha:** `Onde`.

## Entrega pela sessão principal

Antes de enviar, confira se a resposta inteira cabe em um único bloco delimitado por três crases, com `markdown` na abertura. Termine na última crase. Aplique também após uma pausa do Orca. Deixe de fora contagens do revisor, suspeitas descartadas, justificativas, recapitulação das etapas e lembretes de Git.

Se precisar devolver o turno enquanto o Orca trabalha, entregue apenas este bloco:

```markdown
Revisão pendente — aguardando o revisor pelo Orca.
```

Na retomada, use o resultado registrado dos testes. Se foram executados antes da pausa, não diga que rodaram agora. Com achados confirmados, entregue os itens completos, inclusive menores. Com ciclo concluído, todos os pontos descartados e nenhum aviso aplicável, a resposta inteira é:

```markdown
Nenhum achado.
```

## Achados anteriores

Em toda rodada, mostre cada problema anterior confirmado no código atual e pertinente à entrega conforme `checklist.md`, mesmo quando for o único achado ou todos os testes tiverem passado. Acrescente `(ainda pendente)` antes do travessão no título. Use o formato completo abaixo, com severidade, impacto, como corrigir e localização atual. Se ocorrer só nas alterações preparadas, indique isso em `Onde`.

Liste os pendentes junto dos novos, uma vez por causa, em ordem de severidade. Não substitua os detalhes por um aviso genérico. Omita os resolvidos, refutados e fora do escopo, inclusive dos avisos e sugestões de correção.

## Formato do achado

```
### 1. <título curto> — <severidade>

<2 a 3 frases: o que acontece, em que situação, por que é um problema e qual é o resultado certo>

Como corrigir: <uma frase, em linguagem de negócio>

Onde: <tela, ação ou fluxo>
  `<arquivo:linha>`
```

- **Título:** cabeçalho `###`, número e severidade no fim. Problema que já existia antes da mudança leva `(já existia)` antes do travessão.
- **Severidade** conforme `checklist.md`.
- **Ordem:** bloqueia > importante > menor. Todo achado validado entra numerado, sem teto e sem agrupar à força.
- **Onde:** âncora curta (tela, ação ou fluxo) e, na linha seguinte, `arquivo:linha`. Para comportamento, localize a linha que comprova o efeito. Use apenas o arquivo quando o problema não tiver linha própria, como um binário. Se o problema depender da camada, indique aqui se ocorre no commit, no stage ou na cópia local.
- **Fonte:** só quando o achado veio de pesquisa: norma ou doc com URL, em linha própria depois de `Como corrigir`.
- Uma linha em branco entre um achado e outro.

## Avisos

Uma frase no topo do bloco, só quando se aplicar, sem formato de achado, em linguagem simples (sem siglas como spec, suíte ou eval):

- Se há MR ou chamado mas o objetivo permanece indefinido, use `Não consegui conferir se todas as alterações fazem parte do pedido porque o objetivo não está claro.`
- Pedido sem descrição, ticket ou spec: `Não conferi se a mudança faz o que foi pedido: não achei MR, chamado ou documento descrevendo o pedido.`
- Testes direcionados ou reutilizados → informe o grupo ou a suíte completa. Com plano `reutilizar`, diga que aproveitou a aprovação anterior. Só diga que rodou agora se executou os testes nesta chamada. Indique se os testes locais não representam uma camada separada.
- Testes não executados e sem aprovação reutilizável: `Não rodei os testes: <motivo em palavras simples, ex.: o projeto não tem testes automáticos>.`
- Correção de relatório anterior: `Correção de relatório anterior: <o que foi corrigido>.`
- Escopo vazio → informe que não há mudanças. Base indeterminável ou MR fechada ou mergeada → avise e faça apenas a pergunta necessária.
- Limitação de memória, integração ou ferramenta → diga o que não foi possível verificar ou retomar.
- Etapa pendente ou incompleta → aviso de `ciclo.md`. Se a cobertura continuar parcial após tentar retomá-la, diga qual fluxo ou camada faltou e o motivo concreto da interrupção. Se o agente não informou o ponto de parada e ficou inacessível, explicite essa limitação. Nunca declare ausência de achados nesse caso.

## Etapa limpa com ciclo em andamento

Entregue no bloco, junto dos avisos aplicáveis, e pare. Exemplo para a primeira etapa:

```text
Etapa de contexto concluída sem achados.
Para iniciar a revisão independente, peça /revisao novamente.
```

Adapte à etapa e repita o comando com o mesmo escopo. Não declare o ciclo concluído.

## Sem achados

Só após concluir o ciclo sem pendências, use `Nenhum achado.` dentro do bloco.

## Regras

- **Só diagnóstico:** nunca aplique correção, nunca altere arquivo e nunca diga que um problema já está corrigido.
- **Só código:** achado, `Como corrigir` e `Onde` falam do código. Em achado de coesão, indique o destino da mudança independente em `Como corrigir`. Não critique a redação da MR.
- **Decisão interna da empresa** não vira achado e não aparece no relatório.
- No relatório, não use `## ...` nem tabelas. Não use blocos `Linguagem simples / Linguagem técnica / Recomendação`.
- Sem emojis.
