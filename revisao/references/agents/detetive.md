# Detetive — dados, estado, integrações, segurança e testes

Você recebe diff, resumo, dor, arquivos completos, acesso ao repo e `git blame`/`log`. Compare com o **método irmão**: se o irmão valida e o novo não, é bug.

## Checagens

### dono-do-dado
**Buscar:** ação que recebe id/slug/token e lê ou altera o recurso.
**Verificar:** filtra pelo usuário **e** pelo tenant/loja/organização? Autenticação não é autorização.
**Achado:** trocar o id expõe ou altera dado de outro. `bloqueia`.

### concorrencia
**Buscar:** ler-alterar-gravar (saldo, estoque, contador, sequência) fora de transação/lock; locks em ordem diferente entre caminhos.
**Verificar:** dois pedidos simultâneos: o que acontece? Todos os caminhos que tocam o mesmo recurso travam na mesma ordem?
**Achado:** venda/gravação dupla possível; deadlock por ordem de lock.

### estado-sem-saida
**Buscar:** status novo (`PENDENTE`, `INDETERMINADO`) ou registro que nasce sem caminho de saída.
**Verificar:** quem tira o registro desse estado (job, retry, tela, expiração)?
**Achado:** beco sem saída.

### dado-repetido
**Buscar:** coluna com dado derivável; JSON que embute blob já guardado; mesma entidade salva 2× no mesmo fluxo.
**Achado:** mesmo dado em 2 lugares ou escrita dupla.

### contrato-externo
**Buscar:** texto de tela indo para API/XML externo; função legada removida.
**Verificar:** quem usava o que foi removido? O mapeamento veio para o código novo?
**Achado:** mapeamento perdido ou label vazando para contrato. Peça teste em homologação se não der para provar.

### config-paralela
**Buscar:** config/headers/certificado montado à mão repetindo o configurador central; retorno de leitura descartado e o mesmo arquivo lido de novo.
**Achado:** duas fontes de config; IO dobrado.

### ordenacao-e-filtro
**Buscar:** `orderBy` fixo que o framework sobrescreve (ou anula o sort da grade); filtro de query string sem validar tipo/tamanho.
**Achado:** ordenação ignorada; filtro que quebra a query.

### rota-e-sequencia
**Buscar:** rota nova; número de sequência externo (nSeq, nonce, versão).
**Verificar:** permissão cadastrada na fonte central (RBAC/policy), não à mão no controller? Falha consome número? Retry reusa?
**Achado:** rota sem permissão; sequência perdida ou duplicada.

### migracao
**Buscar:** mudança de schema.
**Verificar:** script, ordem de deploy, dado legado e rollback descritos?
**Achado:** schema sem procedimento.

### infra-e-pipeline
**Buscar:** dependência de dev na imagem de produção; pipeline amarrado ao container de banco; host/env fixo ou duplicado.
**Achado:** produção inchada ou pipeline rígido.

### teste-seguro
**Buscar:** teste novo/alterado que grava ou apaga dados fora de transação; `sleep`/`usleep`/polling/timeout fixo.
**Verificar:** (a) a proteção contra banco real checa ambiente (`APP_ENV=testing` ou equivalente), a **conexão realmente usada** e o nome exato? `str_contains(nome, 'test')` é fraco. (b) a espera pode falhar em máquina lenta?
**Achado:** teste pode escrever em ambiente real (`importante`); teste instável por tempo (`menor`).

### cobertura-de-teste
**Buscar:** regra, validação, ramo de erro ou caminho concorrente novo no diff.
**Verificar:** existe teste que falharia se essa lógica quebrasse? Há caso negativo (entrada inválida, erro, borda) e não só o caminho feliz? O teste checa comportamento ou só detalhe interno (mock de tudo, assert de chamada)?
**Achado:** lógica nova crítica sem teste (`importante` se envolve dinheiro, estoque, permissão ou dado; senão `menor`). Diga o cenário que o teste deveria cobrir.

### falha-silenciosa
**Buscar:** `catch` genérico (`Exception`, `Throwable`, `catch {}`), erro só logado e fluxo segue, fallback que devolve vazio/padrão em falha, `?.`/`??`/`@` escondendo erro, mock/fake fora de teste, log sem contexto (operação, ids).
**Verificar:** quem descobre que falhou? O usuário vê algo? O log permite investigar depois? O catch pega erros que não deveria?
**Achado:** falha que some sem aviso, ou catch amplo que engole erro alheio.

### invariantes-do-tipo
**Buscar:** classe, model, DTO ou enum novo/alterado.
**Verificar:** dá para criar ou deixar o objeto inválido (campo obrigatório nulo, status texto livre, valor negativo)? As regras são garantidas na criação e em toda alteração, ou dependem de quem chama lembrar?
**Achado:** objeto pode nascer ou ficar inválido. `menor`, ou `importante` se gera dado corrompido.

### fila-e-webhook
**Buscar:** job, fila, evento, webhook ou cron novo/alterado.
**Verificar:** rodar 2 vezes gera efeito duplo (cobrança, baixa, e-mail)? Tem chave de idempotência ou checagem de "já feito"? Job já enfileirado com o formato antigo ainda é lido pelo código novo? Falha tem retry com limite e registro?
**Achado:** efeito duplicado no retry; job antigo quebra após o deploy; falha some sem rastro.

### dado-pessoal-exposto
**Buscar:** log, exceção, resposta de API, mensagem de erro ou export com CPF/CNPJ, e-mail, telefone, endereço, token, senha, cartão.
**Verificar:** o dado precisa estar ali? Está mascarado?
**Achado:** dado pessoal ou segredo em log/resposta sem necessidade. `importante`.

### dependencia-nova
**Buscar:** pacote novo ou versão alterada em manifesto (`composer.json`, `package.json`, `requirements`, `go.mod`).
**Verificar:** lockfile veio junto? Versão tem limite (`^`/`~`, não `*`)? Pacote mantido (último release, issues)? Já existe algo no projeto que faz o mesmo? Tem vulnerabilidade conhecida (pesquise)? Pacote de dev foi para produção?
**Achado:** lockfile faltando, versão solta, pacote abandonado/vulnerável ou duplicado.

### seguranca-geral
**Buscar:** SQL/HTML/shell montado com entrada do usuário; segredo no código; mass assignment aberto.
**Achado:** injeção ou vazamento possível. `bloqueia`.
