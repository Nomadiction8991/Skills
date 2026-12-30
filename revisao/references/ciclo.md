# Controle das etapas

O estado fica em uma página do ai-memory por branch. Sessão, agente, número da MR e avanço da base não abrem outro ciclo. O script só aplica as regras: não guarda nada.

## Carregar

```bash
python3 "<skill>/scripts/ciclo.py" pagina           # diz qual página ler
estado=$(mktemp)                                     # fora do projeto, só para esta rodada
```

1. Leia a página com `memory_read_page` e guarde o `page_id`. Siga as regras de `memoria.md`.
2. Existe: copie o JSON da seção Estado, sem alterar nada, para o arquivo temporário. Não existe: deixe o arquivo vazio.
3. Abra uma única vez por rodada:

```bash
python3 "<skill>/scripts/ciclo.py" abrir --base "<pai>" --estado "$estado" --tarefa "<MR ou chamado>"
```

Repita `--base` e `--estado` em todas as ações. O script atualiza o arquivo a cada uma. Erro deixa a revisão pendente: não contorne nem edite o JSON. "Copiado com diferença": leia a página e copie de novo.

`tarefa` é só uma etiqueta. Se o usuário começou outra tarefa na mesma branch ou pediu para recomeçar, use `reiniciar`.

## Salvar

Grave **antes de chamar um revisor** (depois de `reservar`), depois de `vincular` ou `liberar`, e ao final. Se a revisão parar no meio, salve também. Use `expected_page_id` e guarde o novo `page_id`. Se a gravação de `reservar` falhar, não chame o revisor.

````markdown
# Revisão de <branch>

- Etapa: <etapa> · Resultado: <achado, limpo, concluído ou em andamento>
- Quando: <data e hora> · Worktree: <pasta>

## Pendências
<uma por linha, ou nenhuma>

## Último relatório
<o texto entregue ao usuário. Durante a etapa, mantenha o anterior.>

## Estado
```json
<conteúdo exato do arquivo temporário>
```
````

`tags: ["revisao"]`, `abstract` com etapa e quantidade de pendências, `expires_at` de 90 dias. Apague o arquivo temporário ao terminar.

## O que muda a etapa

| Situação | Próxima rodada |
|---|---|
| Etapa limpa, mesmo conteúdo | Avança, no mesmo pedido |
| Só commit, stage ou base nova, sem mudar os arquivos da entrega | Mantém a etapa. Os testes repetem se o código de base mudou. |
| Conteúdo mudou depois de etapa limpa sem pendências | Volta a contexto |
| Conteúdo mudou para corrigir pendências | Repete a etapa que as encontrou |
| Conteúdo mudou na etapa Claude | Volta a independente |
| Conteúdo mudou durante a análise | O resultado não vale. Avise. |

## Delegar a etapa independente

Use a delegação nativa com contexto vazio e o modelo da sessão. Se não houver, use o Orca conforme `orca.md`. Se nenhum isolar o contexto, a etapa fica pendente. Não simule o revisor na própria conversa.

Envie: caminho absoluto de `revisor.md`, raiz, comparação exata, lista de arquivos por camada, saída de `pistas.py`, objetivo da mudança e caminhos dos guias. **Não envie** pendências, relatório anterior, memória ou suas suspeitas, e peça para não consultar o ai-memory. Peça somente leitura, sem testes e sem outros agentes.

Se o retorno for parcial, continue com o **mesmo** agente, pedindo só o que falta e sem revelar suas conclusões. Não abra um substituto nesta rodada. Se ele não puder continuar, entregue o que foi validado e avise o que faltou.

## Registrar o resultado

```bash
python3 "<skill>/scripts/ciclo.py" achado --base "<pai>" --estado "$estado" \
  --rechecagem resolvido --rechecagem mantido \
  --pendencia 'HEAD src/pedido.php:48 saldo duplicado na repetição'
```

- Há qualquer achado, inclusive `menor`: use `achado`, com um `--pendencia` por item. A revisão para e a etapa se repete no próximo pedido.
- Nenhum achado: use `limpo`.
- `limpo` exige `--cobertura-completa <etapa>` e testes aprovados.
- `--rechecagem`: um por pendência recebida, na mesma ordem: `mantido`, `resolvido`, `refutado`, `fora-do-escopo` ou `duplicado`. Repita os mantidos em `--pendencia`.
- Revisor do Orca: acrescente `--dispatch <id>`.

Depois, salve a página com o relatório, **antes** de seguir. `parar=false` manda iniciar a rodada de `proxima` agora, conforme o passo 7 de `fluxo.md`. `parar=true` encerra o pedido: há achados ou, com `etapa=concluido`, o ciclo terminou. Se a gravação falhar, não inicie a próxima.

## Etapa Claude

É sempre a última, em rodada própria, depois do independente limpo. O conteúdo precisa ser o mesmo que saiu limpo dele e a suíte completa precisa estar aprovada. Se o Claude achar algo e o código não mudar, reconfira as pendências localmente, sem novo envio. Se todas forem refutadas com prova, use `reiniciar`.
