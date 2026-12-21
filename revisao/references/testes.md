# Testes por impacto

Só o coordenador seleciona e executa os testes. Faça isso antes de delegar a etapa salva. Com dispatch ativo, apenas retome o trabalho e confira o registro da versão. Não inicie testes ou revisores em paralelo.

## Escolha o menor conjunto que cubra o impacto

1. Identifique o comando oficial, consultando na ordem Makefile, guias do projeto, README, manifestos e scripts de teste. Use o ambiente isolado do projeto, no container quando disponível. Preserve a preparação, as variáveis de teste e as dependências do comando oficial.
2. Parta das alterações de **todas** as camadas do inventário. Use o mapa de `graphify.md` para localizar chamadores e consumidores. Confirme no código, procure testes por caminho, símbolo, ação e comportamento. Inclua os testes modificados, os dos consumidores afetados e os de regressão das correções. Confira também os caminhos sem ligação no grafo.
3. Classifique o conjunto pelo maior impacto encontrado.

| Impacto | Decisão |
|---|---|
| `restrito` | A mudança é localizada e os grupos selecionados cobrem os fluxos atingidos. Use filtros aceitos pelo executor do projeto. |
| `critico` | Autenticação, permissões, banco, migrações, contratos compartilhados, configuração global, dependências ou infraestrutura de testes. Rode a suíte completa. |
| `incerto` | Faltam consumidores identificados, cobertura clara ou um filtro confiável. Rode a suíte completa. |

Exemplo de impacto restrito: mudou a edição de produtos e a tela de listagem lê o mesmo dado. Selecione os testes de edição, listagem e regressão do erro corrigido. Se a proteção alterada controla acesso, classifique como crítico.

## Planeje antes de executar

Use o script e os parâmetros de escopo de `ciclo.md`. Exemplo para o modo git, substituindo os identificadores. Cada ação usa o token mais recente.

```bash
python3 "<skill>/scripts/ciclo.py" git planejar --token "<token>" --impacto restrito --ambiente "<ambiente>" --grupo "<grupo>"
```

- `--ambiente` identifica o comando completo, runtime, dependências, configuração de teste e alvo executado. Use uma descrição estável sem segredos. Se algo externo pode ter mudado e você não consegue conferir, use `--refazer`. Use também se o usuário pedir nova execução.
- `--grupo` identifica a lista ordenada de todos os filtros, arquivos e casos selecionados. Sem grupo, a escolha é completa. Não inclua o grupo no identificador de ambiente. O banco grava apenas hashes dos dois identificadores.
- O primeiro planejamento conta como 1. Cada mudança de versão no mesmo escopo soma 1. Repetir a mesma versão ou mudar apenas o filtro não incrementa. Na quinta versão, nas seguintes até passar, e antes do Claude, o script exige a suíte completa. Qualquer aprovação completa zera a contagem.
- Leia `plano` e `testes.tipo`. Com `reutilizar`, não execute nem registre novamente. Um resultado completo cobre qualquer grupo do mesmo ambiente e versão. Um direcionado cobre apenas o mesmo grupo. Com `executar`, rode exatamente o tipo devolvido. Nunca reutilize o resultado de outro escopo.

## Confira o resultado

- Confira se o ambiente contém a versão revisada. Em branch ou ponto fixo, alterações locais fora do escopo exigem uma cópia isolada do alvo. Nos modos auto e git a suíte local cobre o resultado integrado. Se o stage ou commit diferir, valide essas camadas separadamente por leitura e indique a limitação. Nunca atribua ao stage o resultado obtido no disco.
- Confira código de saída, total executado, falhas e grupos cobertos. Só registre `passou` após sucesso de todo o plano. Exemplo: `python3 "<skill>/scripts/ciclo.py" git passou --token "<token-do-plano>"`. Se o filtro não executar os testes esperados, planeje novamente com `--impacto incerto` e execute a suíte completa.
- Em falha, registre `falhou` em vez de `passou`. Se causada pela mudança, reporte como `bloqueia` com `achado`. Uma interrupção, suíte vazia, ambiente inseguro ou falha sem diagnóstico mantém a etapa pendente. Avise e entregue os achados verificáveis sem iniciar outro agente. Não registre sucesso por inferência.
- Para `limpo`, `achado` ou `reservar`, use o token do último registro ou da reutilização. Se a versão mudou durante a execução, descarte o resultado. Sem persistência, aplique as mesmas regras na sessão e execute a completa se a contagem anterior for incerta.
