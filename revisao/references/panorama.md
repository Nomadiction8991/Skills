# Panorama das branches e worktrees

O Git diz **o que mudou**. O ai-memory diz **por que** e em que pé está. Quando divergirem, vale o Git.

| Quando | Passos |
|---|---|
| Durante a revisão | 1 a 3 no passo 2 de `fluxo.md`, com o objetivo desta branch. 5 ao final. |
| "O que está sendo feito no projeto?" | 1, 2 e a tabela |
| "Já tem alguém fazendo X?" | 1 a 3 |
| "Passa isso para a branch Y" | 4 |

Os três últimos são pedidos em conversa: não iniciam revisão, não atualizam branches e exigem só o ai-memory. Leitura e gravação seguem as regras de `memoria.md`.

## 1. Olhar o Git

Na raiz do projeto, rode `python3 "<skill>/scripts/panorama.py"`, com `--base <ref>` se a principal não for encontrada. Ele lista branches e worktrees com trabalho, inclusive sem commit, os arquivos em comum com a branch atual (`em_comum`) e a `pagina` de cada uma. Não faz fetch: referências remotas podem estar antigas.

## 2. Ler os resumos

`memory_recent` com `path_prefix: "branches/"` e `limit: 100`. Leia por `memory_read_page` só as páginas das branches relevantes. Página de branch que não existe mais no Git: ignore e avise.

## 3. Comparar com o serviço

Busque também com `memory_query` e `path_prefix: "branches/"`, usando termos do domínio. Compare **causa, efeito e objetivo**. Arquivo em comum ou nome parecido é só pista: confirme pelos commits e pelo diff, sem alterar a outra worktree.

| Situação | O que dizer |
|---|---|
| Já feito em outra | Não refaça. Diga onde está. |
| Em andamento em outra | Recomende continuar lá ou delegar |
| Parecido, mas outro problema | Siga aqui e avise dos arquivos em comum |
| Nada encontrado | Siga aqui. Diga se faltou consultar algo. |

Em conversa, se já existir em outra, **pergunte** antes de começar aqui. Durante a revisão, avise em uma frase, veja se uma depende da outra conforme `empilhamento.md` e continue: existir outra branch não vira achado por si só.

## 4. Delegar

Só com autorização do usuário. Acrescente ao fim da página da outra branch, com `memory_patch_page` (`append`, `target: end_of_page`), uma linha: `- [ ] <data> de <branch atual>: <pedido, causa e onde>`. Não edite a outra worktree nem inicie agentes nela. Se a página não existir, crie-a pelo passo 5.

## 5. Guardar o resumo

Grave só a página da **branch atual**, e as que faltam se o usuário pediu a visão geral. Não reescreva o objetivo de outra branch sem prova.

```markdown
# <branch>: <objetivo em até 10 palavras>

- Situação: em andamento | em revisão | pronta para MR | parada
- Objetivo: <1 ou 2 frases: problema e resultado esperado>
- Base: <pai> · MR/chamado: <id ou nenhum>
- Worktree: <pasta> em <máquina>
- Áreas: <telas, módulos ou fluxos>
- Falta: <próximos passos ou nada>
- Atualizado: <data> no commit <sha curto>

## Pedidos recebidos
```

- Caminho: o campo `pagina` do script. `tags`: `["branch"]`. `abstract`: o objetivo e a situação. `expires_at`: 90 dias à frente, renovado a cada gravação.
- Leia antes de gravar. Existe: envie `expected_page_id` e preserve os pedidos recebidos, marcando os concluídos. Não existe: `create_only: true`. Se der `precondition_failed`, outra sessão gravou: leia e junte.
- Objetivo desconhecido: escreva `não confirmado`, sem inventar pelo nome da branch.
- Nunca grave código, segredos, dados pessoais ou nomes de clientes.

## Resposta em conversa

Uma tabela curta com branch, objetivo, situação, pasta e sobreposição. Depois, a recomendação em uma frase.
