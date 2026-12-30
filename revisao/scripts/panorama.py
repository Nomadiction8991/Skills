"""Lista o trabalho em andamento por branch e worktree. Somente leitura, sem rede."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def git(*args, pasta=None):
    local = ["-C", str(pasta)] if pasta else []
    saida = subprocess.check_output(["git", "--no-optional-locks", *local, *args], stderr=subprocess.DEVNULL)
    return os.fsdecode(saida)


def nomes(*args, pasta=None):
    return set(filter(None, git(*args, pasta=pasta).split("\0")))


def pagina(branch):
    apelido = re.sub(r"[^a-z0-9]+", "-", branch.lower()).strip("-")[:60]
    return f"branches/{apelido}-{hashlib.sha256(os.fsencode(branch)).hexdigest()[:6]}.md"


def principal(informada):
    candidatas = [informada] if informada else ["origin/HEAD", "origin/main", "origin/master", "main", "master"]
    for ref in candidatas:
        try:
            return ref, git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").strip()
        except subprocess.CalledProcessError:
            continue
    raise ValueError("Branch principal não encontrada. Informe --base")


def worktrees():
    encontradas = {}
    for bloco in git("worktree", "list", "--porcelain").split("\n\n"):
        campos = dict(linha.partition(" ")[::2] for linha in bloco.splitlines())
        if campos.get("branch") and "prunable" not in campos and Path(campos["worktree"]).is_dir():
            encontradas[campos["branch"].removeprefix("refs/heads/")] = campos["worktree"]
    return encontradas


def panorama(base, limite):
    ref_base, sha_base = principal(base)
    atual = git("rev-parse", "--abbrev-ref", "HEAD").strip()
    abertas = worktrees()
    locais, remotas = [], []
    formato = "--format=%(refname)%09%(objectname)%09%(committerdate:short)%09%(symref)"
    for linha in git("for-each-ref", "--sort=-committerdate", formato, "refs/heads", "refs/remotes").splitlines():
        ref, sha, data, link = linha.split("\t")
        if link:
            continue
        if ref.startswith("refs/heads/"):
            locais.append((ref.removeprefix("refs/heads/"), sha, data, "local"))
        else:
            remotas.append((ref.split("/", 3)[3], sha, data, "remota"))
    conhecidas = {nome for nome, *_ in locais}
    candidatas = locais + [r for r in remotas if r[0] not in conhecidas]
    nome_base = re.sub(r"^(refs/heads/|refs/remotes/)?(origin/)?", "", ref_base)
    itens, arquivos = [], {}
    omitidas = 0
    for nome, sha, data, origem in candidatas:
        pasta = abertas.get(nome)
        if nome != atual and nome in (nome_base, "main", "master"):
            continue
        pendentes = set()
        if pasta:
            pendentes = (nomes("diff", "--name-only", "--no-renames", "-z", "HEAD", "--", pasta=pasta)
                         | nomes("ls-files", "--others", "--exclude-standard", "-z", pasta=pasta))
        commits = git("log", "--format=%s", "--no-merges", f"{sha_base}..{sha}").splitlines()
        if not commits and not pendentes and nome != atual:
            continue
        if len(itens) >= limite and nome != atual:
            omitidas += 1
            continue
        try:
            inicio = git("merge-base", sha_base, sha).strip()
        except subprocess.CalledProcessError:
            inicio = sha
        arquivos[nome] = pendentes | nomes("diff", "--name-only", "--no-renames", "-z", inicio, sha, "--")
        itens.append(dict(branch=nome, atual=nome == atual, origem=origem, worktree=pasta, data=data,
                          pagina=pagina(nome), commits=len(commits), assuntos=commits[:5],
                          arquivos=len(arquivos[nome]), sem_commit=len(pendentes)))
    meus = arquivos.get(atual, set())
    for item in itens:
        comuns = [] if item["atual"] else sorted(meus & arquivos[item["branch"]])
        item["em_comum"] = comuns[:10]
        item["total_em_comum"] = len(comuns)
    itens.sort(key=lambda i: (not i["atual"], -i["total_em_comum"]))
    return dict(base=ref_base, branches=itens, omitidas=omitidas)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--base", default="")
    cli.add_argument("--limite", type=int, default=40)
    args = cli.parse_args()
    try:
        print(json.dumps(panorama(args.base, args.limite), ensure_ascii=False, indent=1))
    except (OSError, ValueError, subprocess.CalledProcessError) as erro:
        sys.exit(f"Panorama indisponível: {erro}")
