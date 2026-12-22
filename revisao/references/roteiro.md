# Como revisar um fluxo por vez

Comece pelos pontos que escrevem dados ou provocam efeitos externos. Depois passe pelos leitores e pelas telas. Selecione um fluxo pequeno, como uma operação e seus consumidores. Leia só as seções necessárias do checklist para esse lote. Repita até cobrir o inventário inteiro. Uma função grande pode exigir vários lotes.

## Antes do primeiro lote

Reaproveite inventário, mapa do Graphify e pistas do coordenador. Se as pistas ainda não foram coletadas nesta versão, na raiz rode `python3 "<skill>/scripts/pistas.py" auto --base "<pai>"` com o mesmo modo e base da revisão. Para só commits use `branch --base <ref>`, para ponto fixo `ponto --base <ref>`, para só locais `git` sem base. Cada linha mostra camada, caminho e primeiras ocorrências por assunto. `+` indica linha nova, `-` removida e `=` vizinha. Use como índice de leitura. É uma busca textual, pode sinalizar comentários e omitir código. Revise também os arquivos sem pistas. Se indisponível, localize as operações no diff manualmente.

Abra `lote.md`. Percorra separadamente os grupos indicados pelas pistas e os demais que o diff exigir. Agrupe `reversao` e `estado`, depois `legado`, `entrada`, por fim `recurso` e `gravacao`. Para começar, priorize a implementação e as migrações. Só depois compare com os testes.

## 1. Reconstruir o comportamento

Anote o que entrava antes, o que entra agora e qual efeito chega ao usuário. Abra o código chamado e o primeiro consumidor do retorno. Confira quem chama por outra rota, job ou integração. Identifique uma entrada válida e uma que deveria ser recusada. Verifique a versão certa de cada camada do Git.

## 2. Provar as regras aplicáveis

Aplique o grupo correspondente de `lote.md` a cada fluxo. Selecione os caminhos de produção apontados pelas pistas e os chamadores relevantes. Ao concluir um grupo, confira as respostas antes de passar ao próximo.

- Um resumo como “o cancelamento chama a reposição” deixa a reversão pendente até conferir os saldos por origem.
- Uma observação como “coluna aceita nulo” deixa o legado pendente até simular o leitor de um registro anterior.
- Mostrar a validação sem o valor gravado ou citar o retorno interno sem conferir a resposta pública também deixa o grupo pendente.

Ao encontrar uma lacuna, use uma passada curta no mesmo contexto, restrita ao grupo faltante. Exemplo de tarefa interna: “Aplique Entrada e autorização de `lote.md` aos controladores e telas alterados nesta comparação”. Não abra outro agente nem repita toda a etapa. Depois retome a cobertura restante. Se ainda faltar evidência, mantenha a pendência explícita.

Não presuma que uma diferença é defeito. Procure a proteção em outra camada e a regra que determina o resultado correto. Não invente uma colisão ou uma falha que o contrato do código impossibilita. Se uma dúvida técnica permanecer e impedir a verificação, marque a lacuna.

## 3. Fechar o lote

- Para cada suspeita, mantenha um registro curto com local, cenário, efeito e destino (confirmada, refutada com prova, duplicada com referência, decisão interna ou pendente). Diferencie a mesma causa em duas telas de duas causas diferentes no mesmo arquivo.
- Compare os cenários com as asserções dos testes. Um teste que só observa sucesso pode continuar verde com saldo, estado ou mensagem errados.
- Marque unidades cobertas e as que faltam. Prossiga para o próximo lote mesmo após encontrar o primeiro problema. Ao terminar, confira os efeitos entre lotes e percorra os itens ainda não verificados do checklist.
- Antes da entrega, reconcilie os registros com o relatório. Cada confirmado precisa aparecer ou ter motivo verificável para exclusão nos passos 6–8. Não descarte uma falha só porque o caminho é pouco comum ou o teste atual reproduz o erro. Para falhas anteriores, demonstre o vínculo com a entrega exigido em `checklist.md` ou registre a exclusão por escopo.
