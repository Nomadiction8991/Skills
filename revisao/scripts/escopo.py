"""Descobre a origem da branch e lista as quatro camadas da revisão."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args])


def pai_orca():
    if not shutil.which("orca") or not any(k.startswith("ORCA_") for k in os.environ):
        return None
    try:
        saida = subprocess.check_output(["orca", "worktree", "ps", "--json"],
                                        stderr=subprocess.DEVNULL, timeout=5)
        itens = json.loads(saida)["result"]["worktrees"]
        for atual in itens:
            if atual.get("path") != str(Path.cwd()) or not atual.get("parentWorktreeId"):
                continue
            for pai in itens:
                if (pai.get("worktreeId") == atual["parentWorktreeId"]
                        and pai.get("repoId") == atual.get("repoId")):
                    return pai.get("branch")
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        return None


def descobrir(atual, explicita):
    refs = {}
    for linha in git("for-each-ref", "--format=%(refname) %(objectname) %(symref)",
                     "refs/heads", "refs/remotes").splitlines():
        ref, sha, link = os.fsdecode(linha).split(" ", 2)
        if not link:
            refs[ref] = sha

    def resolver(nome):
        if not nome:
            return None
        for ref in (nome, "refs/heads/" + nome, "refs/remotes/" + nome):
            if ref in refs:
                return ref
        remotas = [r for r in refs if r.startswith("refs/remotes/") and r.split("/", 3)[3] == nome]
        return remotas[0] if len(remotas) == 1 else None

    def validar(nome):
        ref = resolver(nome)
        if not ref or ref == "refs/heads/" + atual:
            raise ValueError(f"Branch pai ausente ou inválida: {nome}")
        return ref

    if explicita:
        return validar(explicita), "informada"
    if atual == "HEAD":
        raise ValueError("HEAD destacado sem branch pai")
    config = subprocess.run(["git", "config", "--get", f"branch.{atual}.base"],
                            stdout=subprocess.PIPE, check=False)
    if config.returncode == 0:
        return validar(os.fsdecode(config.stdout.strip())), "config"
    orca = pai_orca()
    if orca:
        return validar(orca), "orca"

    def candidata(ref):
        return (ref and ref != "refs/heads/" + atual and
                not (ref.startswith("refs/remotes/") and ref.split("/", 3)[3] == atual))

    log = os.fsdecode(git("reflog", "show", "--format=%H %gs", "refs/heads/" + atual))
    primeira = log.splitlines()[-1] if log else ""
    criacao, _, origem = primeira.partition(" branch: Created from ")
    if origem and origem != "HEAD":
        ref = resolver(origem)
        if candidata(ref):
            return ref, "reflog"
    if origem == "HEAD":
        trocas = os.fsdecode(git("reflog", "show", "--format=%H %gs", "HEAD"))
        for linha in reversed(trocas.splitlines()):
            anterior, _, destino = linha.partition(" to ")
            prefixo = criacao + " checkout: moving from "
            if destino == atual and anterior.startswith(prefixo):
                ref = resolver(anterior[len(prefixo):])
                if candidata(ref):
                    return ref, "checkout"
                break
    upstream = os.fsdecode(git("for-each-ref", "--format=%(upstream)",
                               "refs/heads/" + atual)).strip()
    if upstream in refs and candidata(upstream):
        return upstream, "upstream"
    if " commit (initial): " in primeira or " clone: from " in primeira:
        return None, "raiz"

    # Sem registro de criação, só inferir se existir uma ponta ancestral inequívoca.
    merged = os.fsdecode(git("for-each-ref", "--merged=HEAD", "--format=%(refname)",
                             "refs/heads", "refs/remotes")).splitlines()
    candidatas = [r for r in merged if r in refs and candidata(r)]
    if origem and criacao in refs.values():
        exatas = [r for r in candidatas if refs[r] == criacao]
        if exatas:
            candidatas = exatas
    if candidatas:
        pontas = set(os.fsdecode(git("merge-base", "--independent",
                                    *{refs[r] for r in candidatas})).splitlines())
        proximas = [r for r in candidatas if refs[r] in pontas]
        nomes = {r.split("/", 3)[3] if r.startswith("refs/remotes/")
                 else r.removeprefix("refs/heads/") for r in proximas}
        if len(nomes) == 1:
            return proximas[0], "grafo"
    raise ValueError("Pai ambíguo ou ausente. Confira o destino da MR antes de pedir a base.")


def escopo(base):
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("Execute na raiz do worktree")
    atual = os.fsdecode(git("rev-parse", "--abbrev-ref", "HEAD").strip())
    pai, fonte = descobrir(atual, base)
    head = git("rev-parse", "HEAD").strip().decode()
    bases = git("merge-base", "--all", pai, head).decode().splitlines() if pai else [head]
    if len(bases) != 1:
        raise ValueError("Ancestral comum ambíguo")
    inicio = bases[0]

    def nomes(*args):
        return [os.fsdecode(x) for x in git(*args).split(b"\0") if x]

    def diff(*args):
        return nomes("diff", "--no-ext-diff", "--no-renames", "--name-only", "-z", *args, "--")

    return dict(branch=atual, pai=pai, fonte=fonte, inicio=inicio, head=head,
                commits=git("rev-list", f"{pai}..{head}").decode().splitlines() if pai else [],
                commitados=diff(inicio, head), stage=diff("--cached", head),
                locais=diff(), novos=nomes("ls-files", "--others", "--exclude-standard", "-z"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base")
    try:
        print(json.dumps(escopo(parser.parse_args().base)))
    except (OSError, ValueError, subprocess.CalledProcessError) as erro:
        sys.exit(f"Revisão pendente: {erro}")
