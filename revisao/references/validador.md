# Validação local pelo coordenador

Aplique esta lista no próprio contexto para achados `bloqueia` e `importante`. Não delegue. Somente leitura. Confira **cada achado separadamente** — não aprove ou descarte em bloco.

Use o mapa de símbolos recebido para localizar o fluxo. Para investigar uma ligação ausente, use `graphify.md` se houver grafo local.

Para cada achado:

1. Abra `arquivo:linha` no código atual. O trecho existe na camada indicada? Confira HEAD, índice ou disco conforme o escopo. Se já existia, aplique o critério de relação com a mudança de `checklist.md`. Arquivo novo ainda não adicionado ao git (modos auto e git) conta inteiro como introduzido.
2. Refaça o cenário: com aquela entrada/estado, o resultado errado acontece mesmo? Procure algo que já trate o caso (middleware, validação, teste, método irmão).
3. Para reversão confira a origem, o saldo e o efeito já ocorrido. Para perda de entrada compare fonte validada e gravada. Para migração percorra ao menos um registro anterior.
4. Se cita guia, confira a regra literal e se o caminho do guia cobre o arquivo.
5. Se cita chamadores, confira a lista.
6. Dúvida técnica, legal ou de mercado → pesquise (repo, doc oficial, internet) e cite a fonte.

Registre internamente uma decisão por achado.

```
Achado: <título>
Veredicto: confirmado | fora-do-escopo | descartado | pergunta
Motivo: <1-2 frases, com fonte se pesquisou>
Severidade final: bloqueia | importante | menor
```

- `descartado` só quando a verificação ou a pesquisa mostrar que não é problema.
- `pergunta` quando depender de decisão interna da empresa: inclua a pergunta e as opções.
