"""Localiza pontos do diff que merecem uma verificação dirigida. Não emite achados."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

REGRAS = {
    "reversao": r"cancel|estorn|devol|reembols|refund|revert|restore|rollback|undo|revers|compens",
    "estado": r"status|state|transi[cç]|idempoten|lockForUpdate|for update",
    "legado": r"nullable|addColumn|alter table|schema::|is_numeric|is_array|json_decode|JSON\.parse",
    "entrada": r"request\b|req\.|getContent\(|query_string|FormData|validate\(|validated\(",
    "recurso": r"upload|storage|hasFile|[.>](store|delete|unlink|put|move|remove)\(|asset\(",
    "gravacao": r"[.>](save|update|insert|create|commit|dispatch|send|publish)\(",
}
PADROES = {nome: re.compile(expr, re.I) for nome, expr in REGRAS.items()}
HUNK = re.compile(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", "--literal-pathspecs", *args])


def alteracoes(patch):
    antigo = novo = None
    for linha in patch.splitlines():
        cabecalho = HUNK.match(linha)
        if cabecalho:
            antigo, novo = map(int, cabecalho.groups())
        elif antigo is not None:
            if linha.startswith("-"):
                yield "-" + str(antigo), linha[1:]
                antigo += 1
            elif linha.startswith("+"):
                yield "+" + str(novo), linha[1:]
                novo += 1
            elif linha.startswith(" "):
                yield "=" + str(novo), linha[1:]
                antigo += 1
                novo += 1


def camadas(modo, base):
    if modo != "git":
        if not base:
            raise ValueError("Informe --base no modo escolhido")
        sha = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").decode().strip()
        yield "commits", (sha + "...HEAD",)
    if modo in ("git", "auto"):
        yield "stage", ("--cached",)
        yield "local", ()
        yield "novo", None


def examinar(modo, base):
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("Execute na raiz do worktree")
    for camada, opcoes in camadas(modo, base):
        if opcoes is None:
            nomes = git("ls-files", "--others", "--exclude-standard", "-z")
        else:
            nomes = git("diff", "--no-renames", "--name-only", "-z", *opcoes, "--")
        for nome in nomes.split(b"\0"):
            if not nome:
                continue
            caminho = Path(os.fsdecode(nome))
            if opcoes is None:
                if caminho.is_symlink() or not caminho.is_file() or caminho.stat().st_size > 2_000_000:
                    yield [camada, str(caminho), "conferir manualmente"]
                    continue
                dados = caminho.read_bytes()
                linhas = (("+" + str(n), texto) for n, texto in
                          enumerate(dados.decode(errors="replace").splitlines(), 1))
            else:
                dados = git("diff", "--no-renames", "--no-ext-diff", "--no-textconv",
                            "--no-color", "-U6", *opcoes, "--", nome)
                linhas = alteracoes(dados.decode(errors="replace"))
            if b"\0" in dados or b"Binary files " in dados:
                yield [camada, str(caminho), "conferir binário"]
                continue
            pontos = {}
            for numero, texto in linhas:
                for regra, padrao in PADROES.items():
                    if numero.startswith("=") and regra not in ("reversao", "gravacao", "recurso"):
                        continue
                    if padrao.search(texto):
                        pontos.setdefault(regra, []).append(numero)
            if pontos:
                # Só os primeiros locais de cada grupo. A cobertura vem do inventário.
                resumo = {k: v if len(v) <= 6 else v[:6] + [f"mais {len(v)-6}"] for k, v in pontos.items()}
                yield [camada, str(caminho), resumo]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("modo", choices=("auto", "branch", "git", "ponto"))
    cli.add_argument("--base")
    args = cli.parse_args()
    try:
        for item in examinar(args.modo, args.base):
            print(json.dumps(item, ensure_ascii=True))
    except (OSError, ValueError, subprocess.CalledProcessError) as erro:
        sys.exit(f"Triagem incompleta: {erro}")
