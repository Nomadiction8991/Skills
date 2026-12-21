# Testes por impacto

Só o coordenador seleciona e executa os testes. Faça isso antes de delegar a etapa salva. Com dispatch ativo, apenas retome o trabalho e confira o registro da versão. Não inicie testes ou revisores em paralelo.

## Escolha o menor conjunto que cubra o impacto

1. Identifique o comando oficial, consultando na ordem Makefile, guias do projeto, README, manifestos e scripts de teste. Use o ambiente isolado do projeto, no container quando disponível. Preserve a preparação, as variáveis de teste e as dependências do comando oficial.
2. Parta das alterações de **todas** as camadas do inventário. Use o mapa de `graphify.md` para localizar chamadores e consumidores. Confirme no código, procure testes por caminho, símbolo, ação e comportamento. Inclua os testes modificados, os dos consumidores afetados e os de regressão das correções. Confira também os caminhos sem ligação no grafo.
3. Classifique o conjunto pelo maior impacto encontrado.

| Impacto | Decisão |
|---|---|
| `restrito` | A mudança é localizada e os grupos selecionados cobrem os fluxos atingidos. Use filtros aceitos pelo executor do projeto. |
| `critico` | Autenticação, permissões, banco, migrações, contratos compartilhados, configuração global, dependências ou infraestrutura de testes. Exige aprovação completa. |
| `incerto` | Faltam consumidores identificados, cobertura clara ou um filtro confiável. Exige aprovação completa. |

Exemplo de impacto restrito: mudou a edição de produtos e a tela de listagem lê o mesmo dado. Selecione os testes de edição, listagem e regressão do erro corrigido. Se a proteção alterada controla acesso, classifique como crítico.

## Planeje antes de executar

Use o script e os parâmetros de escopo de `ciclo.md`. Exemplo para o modo git, substituindo os identificadores. Cada ação usa o token mais recente.

```bash
python3 "<skill>/scripts/ciclo.py" git planejar --token "<token>" --impacto restrito --ambiente "<ambiente>" --grupo "<grupo>"
```

- `--ambiente` identifica o comando completo, runtime, dependências, configuração de teste e alvo executado. Use uma descrição estável sem segredos. Se algo externo pode ter mudado e você não consegue conferir, use `--refazer`. Use também se o usuário pedir nova execução.
- `--grupo` identifica a lista ordenada de todos os filtros, arquivos e casos selecionados. Sem grupo, a escolha é completa. Não inclua o grupo no identificador de ambiente. O banco grava apenas hashes dos dois identificadores. Mantenha a mesma identificação entre etapas. Deixe de fora o nome do revisor, a etapa, a data e identificadores temporários do container.
- O primeiro planejamento conta como 1. Cada mudança de versão no mesmo escopo soma 1. Repetir a mesma versão ou mudar apenas o filtro não incrementa. Na quinta versão, nas seguintes até passar, e antes do Claude, o script exige aprovação da suíte completa. Mudar de revisor ou entrar no Orca não justifica `--refazer`. Qualquer aprovação completa zera a contagem.
- Leia `plano` e `testes.tipo`. Com `reutilizar`, não execute nem registre novamente. Um resultado completo cobre qualquer grupo do mesmo ambiente e versão. Um direcionado cobre apenas o mesmo grupo. Com `executar`, rode exatamente o tipo devolvido. Nunca reutilize o resultado de outro escopo.

## Prepare e restaure o ambiente na mesma chamada

Com plano `reutilizar`, deixe os serviços como estão. Com `executar`, o coordenador cuida do ambiente sem pedir autorização para a subida normal nem exigir outro `/revisao`.

1. Leia os alvos `up`, `down` e de testes do Makefile, suas dependências e os scripts chamados. Confira o projeto Compose, os arquivos de configuração e os serviços do worktree atual. Registre internamente quais já estavam ativos e quais existiam parados. Use o mesmo escopo na subida, nos testes e na limpeza.
2. Se os serviços necessários já estão prontos, use-os. Se estão desligados, execute `make up` na raiz do worktree quando for o procedimento seguro do projeto. Sem esse alvo, siga o equivalente documentado, como `docker compose up -d` com a configuração correta. Se parte já estava ativa, inicie só o que falta sem recriar os demais. Verifique antes se a subida executa migrações, limpeza ou outras operações sobre dados. Evite qualquer ação destrutiva ou que interfira em outro worktree.
3. Aguarde a prontidão dos serviços com limite de tempo. Em falha, confira o estado e os registros relevantes sem expor segredos. Tente a alternativa segura prevista pelo projeto. Antes dos testes, confirme a conexão efetiva do executor e que qualquer banco sujeito a limpeza ou escrita é exclusivo para testes desta execução. Confira também os volumes e os serviços externos afetados. Um container separado por si só não garante isso. Se necessário, use o ambiente descartável previsto no projeto. Se ainda houver risco concreto ou faltar comprovação do isolamento, informe o impedimento específico e continue as verificações independentes.
4. Ao terminar os testes, inclusive em falha ou subida parcial, restaure o estado inicial antes de delegar ou entregar. Use `make down` se a revisão criou todo o ambiente e o alvo só encerra esses recursos com segurança. Se havia serviços parados, devolva-os ao estado parado sem removê-los. Preserve os que já estavam ativos e os que passaram a ser usados por terceiros. Nunca apague volumes ou dados. Confira o estado final e avise se alguma restauração ficou pendente.

## Confira o resultado

- Confira se o ambiente contém a versão revisada. Em branch ou ponto fixo, alterações locais fora do escopo exigem uma cópia isolada do alvo. Nos modos auto e git a suíte local cobre o resultado integrado. Se o stage ou commit diferir, valide essas camadas separadamente por leitura e indique a limitação. Nunca atribua ao stage o resultado obtido no disco.
- Confira código de saída, total executado, falhas e grupos cobertos. Só registre `passou` após sucesso de todo o plano. Exemplo: `python3 "<skill>/scripts/ciclo.py" git passou --token "<token-do-plano>"`. Se o filtro não executar os testes esperados, planeje novamente com `--impacto incerto` e execute a suíte completa.
- Em falha, registre `falhou` em vez de `passou`. Se causada pela mudança, reporte como `bloqueia` com `achado`. Uma interrupção, suíte vazia, ambiente inseguro ou falha sem diagnóstico mantém a etapa pendente. Avise e entregue os achados verificáveis sem iniciar outro agente. Não registre sucesso por inferência.
- Para `limpo`, `achado` ou `reservar`, use o token do último registro ou da reutilização. Se a versão mudou durante a execução, descarte o resultado. Sem persistência, aplique as mesmas regras na sessão e execute a completa se a contagem anterior for incerta.
