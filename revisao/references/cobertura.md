# Inventário e cobertura

O coordenador monta o inventário antes da análise. Use nomes completos, inclusive exclusões, renomeações e mudanças de modo. Separe staged e unstaged mesmo se uma alteração desfizer a outra. Acrescente os não rastreados não ignorados. Em auto, inclua também os commits exclusivos e o diff commitado desde `inicio`. Confira os trechos no commit (`git show HEAD:<caminho>`), no índice (`git show :<caminho>`) e no disco conforme a camada. Em branch/ponto compare a base comum com HEAD e leia as versões de HEAD. Não misture mudanças locais. Para exclusões leia o lado anterior. Não siga links para fora do projeto.

Se já recebeu um mapa do Graphify desta versão, use-o para navegar. Para lacunas, consulte `graphify.md` quando houver `graphify-out/`. Verifique os caminhos no código, inclusive os que o mapa não cobre.

## Evidências

Aplique `roteiro.md` por lote e inclua no retorno ao coordenador os registros factuais de `lote.md`, agrupando só os casos com o mesmo comportamento comprovado. Numere os trechos do diff por arquivo e lado. Conte arquivo novo inteiro como uma unidade. Para binários, dependências ou código gerado, confira origem, consumidores e mudança de contrato. Se não der para avaliar o impacto, marque pendência.

Cada revisor devolve ao coordenador, antes dos achados, um registro curto por fluxo. No contexto atual mantenha-o interno. Exemplo:

```text
Escopo: <versão e comparação>
Cobertos: <arquivo e unidades> | <entrada → efeito> | <prova no código ou teste>
Pendente: <unidades e motivo ou nenhuma>
Resultado: <achados com evidências ou zero explícito>
```

Após cada lote, conserve a lista das unidades restantes, as evidências e os achados, sem copiar os arquivos inteiros. Se faltarem trechos, continue pelo próximo lote sem aguardar instruções. Se precisar comunicar progresso, prossiga após a atualização. Só devolva cobertura parcial diante de um impedimento concreto. Identifique as unidades e camadas restantes, as evidências já obtidas, o que tentou e o obstáculo. Ao final compare a união das unidades com o inventário. Identifique separadamente omissões de requisitos e desvios de guias. Para qualquer item inaplicável registre o motivo por grupo. Lista de caminhos sem evidência não basta. Não exponha o inventário no relatório ao usuário.
