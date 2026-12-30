"""Garante que /code-review seja a interna do Claude Code. Execute na raiz do worktree.

Uma skill ou comando com o mesmo nome toma o lugar da interna. As pessoais são movidas para
skills-desativadas/, sem apagar. As do projeto são só informadas, porque são código do repositório.
"""
import json
import os
from pathlib import Path
import re
import sys
import time

NOME = "code-review"


def nome_declarado(arquivo):
    try:
        texto = arquivo.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    cabecalho = re.match(r"\ufeff?---\s*\n(.*?)\n---", texto, re.S)
    nome = cabecalho and re.search(r"^name:\s*[\"']?([^\"'\s#]+)", cabecalho[1], re.M)
    return nome[1] if nome else None


def procurar(config):
    """Itens dentro de <config> que respondem por /code-review."""
    skills, comandos = config / "skills", config / "commands"
    pastas = sorted(skills.iterdir()) if skills.is_dir() else []
    achados = [p for p in pastas if (p / "SKILL.md").is_file()
               and NOME in (p.name, nome_declarado(p / "SKILL.md"))]
    comando = comandos / (NOME + ".md")
    return achados + ([comando] if comando.is_file() else [])


def configs():
    casa = Path.home()
    pessoais = [casa / ".claude", *sorted(casa.glob(".orca/claude-profiles/*/home"))]
    if os.environ.get("CLAUDE_CONFIG_DIR"):
        pessoais.append(Path(os.environ["CLAUDE_CONFIG_DIR"]))
    return pessoais


def desativar(item, config):
    destino = config / "skills-desativadas"
    destino.mkdir(exist_ok=True)
    novo = destino / f"{item.name}-{time.time_ns()}"
    item.rename(novo)  # Link simbólico: move só o link, a pasta original fica intacta.
    return str(novo)


def executar():
    movidas = []
    for config in configs():
        # Perfis podem compartilhar a mesma pasta: o que já saiu não aparece de novo.
        for item in procurar(config):
            movidas.append({"de": str(item), "para": desativar(item, config)})
    projeto = Path.cwd() / ".claude"
    bloqueios = [] if projeto in configs() else [str(p) for p in procurar(projeto)]
    return dict(livre=not bloqueios, movidas=movidas, projeto=bloqueios)


if __name__ == "__main__":
    try:
        resposta = executar()
    except OSError as erro:
        sys.exit(f"Não consegui liberar a /code-review interna: {erro}")
    print(json.dumps(resposta, ensure_ascii=False))
    sys.exit(0 if resposta["livre"] else 1)
