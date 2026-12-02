# Referência — GitHub via `gh` (CLI do GitHub)

Usar quando o remote do projeto apontar para `github.com` (ou GitHub Enterprise) e não houver MCP do GitHub conectado na sessão.

## Regras

- Rodar sempre de dentro do repo (o `gh` descobre o repositório pelo remote). Fora do repo, ou para outro projeto, passar `-R <owner/repo>`.
- Nunca usar modo interativo: passar título, corpo e flags explicitamente. Nunca `--web`.
- Nunca exibir tokens (`gh auth status` já mascara).
- Descrição com várias linhas: gravar num arquivo temporário e usar `--body-file <arquivo>`.
- Prévia + confirmação de `regras-gerais.md` continuam valendo igual ao GitLab.
- Saída em JSON quando precisar de campos exatos: `--json <campos>`.

## Mapeamento de Operações → `gh`

| Operação | Comando `gh` |
|---|---|
| Listar | `gh pr list` (`--assignee @me`, `--author @me`, `--state open\|closed\|merged\|all`, `--search "<query>"`, `--base <destino>`, `--head <origem>`) |
| Ver | `gh pr view <number>` (`--comments` inclui comentários) |
| Diff / arquivos | `gh pr diff <number>` (`--name-only` para listar arquivos) |
| Comentários | `gh pr view <number> --comments` |
| Comentar | `gh pr comment <number> --body "<texto>"` |
| Aprovar | `gh pr review <number> --approve` (`--body "<texto>"` opcional) |
| Solicitar mudanças | `gh pr review <number> --request-changes --body "<texto>"` |
| Criar | `gh pr create --head <origem> --base <destino> --title "<título>" --body-file <arquivo> [--assignee @me]` |
| Atualizar | `gh pr edit <number> [--title "<título>"] [--body-file <arquivo>] [--base <destino>]` |
| Merge | `gh pr merge <number>` (`--merge` \| `--squash` \| `--rebase`, `--delete-branch` conforme confirmado) |
| Usuário logado | `gh api user` |
