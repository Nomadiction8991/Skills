# Testes

Só o coordenador roda, antes de delegar. Com revisor ativo, não rode.

## 1. Escolher

Ache o comando oficial em Makefile, guias, README e manifestos. Use o ambiente isolado do projeto. Escolha os testes alterados, os dos consumidores afetados e os de regressão.

| Impacto | Quando | Suíte |
|---|---|---|
| `restrito` | Mudança localizada, com testes que cobrem os fluxos | Só os grupos afetados |
| `critico` | Autenticação, permissão, banco, migração, contrato compartilhado, dependência ou infraestrutura | Completa |
| `incerto` | Consumidores, cobertura ou filtro duvidosos | Completa |

## 2. Planejar

```bash
python3 "<skill>/scripts/ciclo.py" planejar --base "<pai>" --estado "$estado" --impacto restrito --ambiente "<ambiente>" --grupo "<grupo>"
```

- `--ambiente`: comando, versão da linguagem, dependências e alvo. `--grupo`: lista ordenada dos filtros. Use os mesmos textos entre etapas, sem data, nome de etapa ou segredo.
- `reutilizar`: não rode nem registre de novo.
- `executar`: rode o tipo indicado em `testes.tipo`. O script exige a suíte completa na quinta versão sem uma e na etapa Claude.
- `--refazer`: só se algo externo mudou ou o usuário pediu.

## 3. Preparar o ambiente

O padrão dos projetos é `make up` para subir tudo e `make down` para derrubar. A subida normal não precisa de autorização.

1. Leia os alvos `up` e `down` do Makefile e o Compose. Anote o que já estava ativo e o que existia parado.
2. Com tudo desligado, rode `make up` na raiz da worktree. Parte já ativa: suba só o que falta.
3. Sem `make up`, descubra como o projeto sobe, nesta ordem: outros alvos do Makefile, guias e README, scripts do projeto, `docker compose up -d` com o arquivo correto. Não invente configuração.
4. Antes de subir, confira se o comando limpa ou altera dados, ou afeta outra worktree. Espere ficar pronto, com limite de tempo.
5. **Confirme a conexão efetiva** e que o banco sujeito a escrita ou limpeza é exclusivo de teste. Container separado não prova isso. Na dúvida, não rode: informe o risco.
6. Ao terminar, mesmo com falha, volte ao estado inicial. Se você subiu tudo, use `make down`. Sem ele, ou se parte já estava ativa, pare só o que você subiu. Nunca apague volumes ou dados.

## 4. Registrar

- Confira código de saída, total executado e grupos cobertos. Suíte vazia não passou.
- Registre com a ação `passou` ou `falhou`.
- Falha causada pela mudança é achado `bloqueia`. Interrupção ou falha sem diagnóstico deixa a revisão incompleta.
- Filtro que não executou o esperado: planeje de novo como `incerto`.
- Os testes locais validam o disco. Se stage ou commit diferem, confira essas camadas por leitura e avise.
