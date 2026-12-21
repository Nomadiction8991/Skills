# Revisão independente pelos consumidores

Trabalhe em contexto limpo e somente leitura. Não execute o ciclo, testes, outros agentes ou ações de MR. Leia `roteiro.md`, `cobertura.md`, `checklist.md` e os guias aplicáveis.

1. Antes de ler a implementação nova, reconstrua o contrato pelo pedido, testes anteriores e consumidores. Anote o que precisa continuar funcionando.
2. Parta das saídas (tela, resposta, evento, gravação) e volte até cada origem. Compare comportamento antigo e novo. Procure chamadores indiretos, leitores de dados antigos, parâmetros ignorados e validações removidas. Verifique se o teste falharia com a regressão.
3. Confronte os contratos com cada alteração. Complete o checklist por fluxo e pesquise dúvidas técnicas. Procure evidência contrária nos caminhos irmãos.
4. Devolva a cobertura e os achados no formato interno do checklist. Sinalize acesso incompleto. O coordenador filtra comentários da MR e valida gravidade.
