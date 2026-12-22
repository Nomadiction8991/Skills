"""Coordenador local da revisão. Execute na raiz do worktree."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import uuid

ETAPAS = ("contexto", "independente", "adversarial", "claude")


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args])


def identidade(modo, base, tarefa):
    raiz = Path.cwd().resolve()
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("Execute na raiz do worktree")
    branch = git("rev-parse", "--abbrev-ref", "HEAD").strip()
    head = git("rev-parse", "HEAD").strip()
    if branch == b"HEAD":
        branch = head
    origem = b""
    versao = hashlib.sha256(head)
    if modo != "git":
        if not base:
            raise ValueError("Informe --base")
        origem = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").strip()
        versao.update(origem)
    if modo in ("git", "auto"):
        if modo == "git" and base:
            raise ValueError("Modo git não recebe base")
        if git("ls-files", "-u"):
            raise ValueError("Há conflitos no índice")
        for opcoes in [("--cached",), ()]:
            versao.update(git("diff", "--no-ext-diff", "--no-textconv",
                              "--binary", "--no-color", *opcoes, "--"))
            versao.update(b"\0")
        for nome in git("ls-files", "--others", "--exclude-standard", "-z").split(b"\0"):
            if not nome:
                continue
            arquivo = Path(os.fsdecode(nome))
            versao.update(nome + b"\0" + str(arquivo.lstat().st_mode).encode() + b"\0")
            if arquivo.is_symlink():
                versao.update(os.readlink(nome))
            elif arquivo.is_file():
                with arquivo.open("rb") as entrada:
                    for bloco in iter(lambda: entrada.read(65536), b""):
                        versao.update(bloco)
            else:
                raise ValueError("Arquivo novo não suportado")
            versao.update(b"\0")
    partes = (os.fsencode(raiz), branch, modo.encode(), base.encode(), origem)
    prefixo = b"\0".join(partes) + b"\0"
    return (hashlib.sha256(prefixo + tarefa.encode()).hexdigest(),
            hashlib.sha256(prefixo).hexdigest(), versao.hexdigest())


def reconciliar(estado, args):
    anteriores = estado.get("pendencias", [])
    if len(anteriores) != len(args.rechecagem):
        raise ValueError(f"Reconfira os {len(anteriores)} achados anteriores na ordem")
    if args.acao == "limpo" and ({"mantido", "duplicado"}.intersection(args.rechecagem) or args.pendencia):
        raise ValueError("Ainda há achados")
    if args.acao == "achado" and not args.pendencia:
        raise ValueError("Registre uma referência por achado com --pendencia")
    if args.rechecagem.count("mantido") > len(args.pendencia):
        raise ValueError("Faltam referências aos achados mantidos")
    for ref in args.pendencia:
        if not ref.strip() or len(ref) > 512 or not ref.isprintable():
            raise ValueError("Use referência curta sem quebras de linha")
    estado["pendencias"] = args.pendencia


def planejar(estado, args, versao):
    if not args.impacto or not args.ambiente.strip():
        raise ValueError("Informe --impacto e --ambiente")
    anterior = estado.get("testes", {})
    mudou = anterior.get("versao") != versao
    contador = anterior.get("contador", 0) + int(mudou)
    ambiente = hashlib.sha256(args.ambiente.encode()).hexdigest()
    grupo = hashlib.sha256(args.grupo.encode()).hexdigest() if args.grupo.strip() else None
    mesma = not mudou and anterior.get("ambiente") == ambiente
    obrigatoria = (estado["etapa"] == "claude" or contador >= 5
                   or args.impacto != "restrito" or not grupo
                   or (not mudou and anterior.get("tipo") == "completa"))
    completa = anterior.get("tipo") == "completa"
    coberto = completa or (not obrigatoria and grupo == anterior.get("grupo"))
    reutilizar = (mesma and anterior.get("resultado") == "passou"
                  and coberto and not args.refazer)
    estado["testes"] = dict(versao=versao, contador=contador, ambiente=ambiente,
                            tipo="completa" if obrigatoria else "direcionada",
                            grupo=None if obrigatoria else grupo,
                            resultado="passou" if reutilizar else "pendente")
    estado["plano"] = "reutilizar" if reutilizar else "executar"


def registrar_testes(estado, acao, versao):
    testes = estado.get("testes", {})
    if (estado.get("plano") != "executar" or testes.get("versao") != versao
            or testes.get("resultado") != "pendente"):
        raise ValueError("Planeje os testes desta versão antes de registrar")
    testes["resultado"] = acao
    estado["plano"] = "registrado"
    if acao == "passou" and testes["tipo"] == "completa":
        testes["contador"] = 0


def exigir_testes(estado, versao):
    testes = estado.get("testes", {})
    if (estado.get("plano") not in ("reutilizar", "registrado")
            or testes.get("versao") != versao or testes.get("resultado") != "passou"):
        raise ValueError("Testes pendentes nesta rodada")
    if estado["etapa"] == "claude" and testes["tipo"] != "completa":
        raise ValueError("Claude exige suíte completa aprovada nesta versão")


def executar(args):
    if args.retomar_sem_tarefa and (args.acao != "abrir" or not args.tarefa.strip()):
        raise ValueError("Use --retomar-sem-tarefa apenas em abrir com --tarefa")
    chave, sem_tarefa, versao = identidade(args.modo, args.base, args.tarefa)
    pasta = (Path(os.getenv("XDG_STATE_HOME") or Path.home() / ".local/state") / "revisao").resolve()
    if Path.cwd() in (pasta, *pasta.parents):
        raise ValueError("Estado precisa ficar fora do projeto")
    os.umask(0o077)
    pasta.mkdir(parents=True, exist_ok=True, mode=0o700)
    with sqlite3.connect(pasta / "ciclos.sqlite3") as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS ciclos (chave TEXT PRIMARY KEY, dados TEXT)")
        if args.retomar_sem_tarefa:
            # Mova o registro uma vez. Se o destino existe, preserve os dois ciclos.
            db.execute("UPDATE OR IGNORE ciclos SET chave=? WHERE chave=?", (chave, sem_tarefa))
        linha = db.execute("SELECT dados FROM ciclos WHERE chave=?", (chave,)).fetchone()
        estado = json.loads(linha[0]) if linha else dict(etapa="contexto", dispatch=None)
        estado.setdefault("pendencias", [])
        acao = args.acao
        if acao != "abrir" and (not args.token or estado.get("token") != args.token):
            raise ValueError("Token obsoleto ou de outro escopo")
        mudou = estado.get("versao") != versao
        ativo = estado["dispatch"]
        etapa = estado["etapa"]
        # Só a versão liberada pela revisão adversarial pode chegar ao Claude.
        # Preserve o dispatch antigo até o coordenador reconciliar seu resultado.
        if etapa == "claude" and mudou and (
            (acao == "abrir" and not ativo) or acao == "liberar"
        ):
            estado["etapa"] = "adversarial"
        if acao in ("reservar", "limpo"):
            exigir_testes(estado, versao)
        if acao == "abrir":
            # Uma alteração após uma etapa limpa invalida a autorização anterior.
            # Correções com pendências continuam na etapa que as encontrou.
            if mudou and not ativo and not estado["pendencias"] and etapa != "claude":
                estado["etapa"] = "contexto"
            if linha and (ativo or not mudou):
                return dict(estado, obsoleto=mudou)
        elif acao == "liberar":
            if not ativo or ativo != args.dispatch:
                raise ValueError("Reserva ou dispatch incorreto")
            estado["dispatch"] = None
        elif mudou and acao != "vincular":
            raise ValueError("Versão mudou durante a revisão")
        elif acao == "vincular":
            if ativo != "reservado" or not args.dispatch or args.dispatch == ativo:
                raise ValueError("É preciso uma reserva e um ID válido")
            estado["dispatch"] = args.dispatch
        elif ativo and (ativo == "reservado" or args.dispatch != ativo):
            raise ValueError("Dispatch pendente ou incorreto")
        elif acao in ("planejar", "passou", "falhou"):
            if ativo:
                raise ValueError("Resolva primeiro o dispatch ativo")
            if acao == "planejar":
                planejar(estado, args, versao)
            else:
                registrar_testes(estado, acao, versao)
        elif acao == "reservar":
            if not args.revisor or args.revisor != etapa:
                raise ValueError(f"Reserva exige --revisor correspondente à etapa {etapa}")
            if etapa == "claude" and estado["pendencias"]:
                raise ValueError("Claude já encontrou problemas nesta versão. Aguarde correções.")
            if ativo or etapa not in ETAPAS[1:]:
                raise ValueError("Reserva indisponível")
            estado["dispatch"] = "reservado"
        elif acao == "reiniciar":
            if ativo:
                raise ValueError("Resolva o dispatch antes de reiniciar")
            estado["etapa"] = "contexto"
            estado["pendencias"] = []
        elif acao in ("limpo", "achado"):
            if bool(args.dispatch) != bool(ativo) or (etapa == "claude" and acao == "limpo" and not ativo):
                raise ValueError("Resultado sem dispatch correspondente")
            if acao == "limpo" and args.cobertura_completa != etapa:
                raise ValueError(f"Confirme a cobertura da etapa com --cobertura-completa {etapa}")
            reconciliar(estado, args)
            estado["dispatch"] = None
            if acao == "limpo":
                if etapa == ETAPAS[-1]:
                    # O próximo ciclo pode reutilizar a suíte da mesma versão.
                    estado["etapa"] = "contexto"
                else:
                    estado["etapa"] = ETAPAS[ETAPAS.index(etapa) + 1]
        if acao in ("limpo", "achado", "reiniciar", "liberar", "abrir"):
            estado.pop("plano", None)
        estado["token"] = uuid.uuid4().hex
        if acao != "vincular":
            estado["versao"] = versao
        db.execute("INSERT OR REPLACE INTO ciclos VALUES (?, ?)", (chave, json.dumps(estado)))
        # O recibo terminal não entrega a credencial da próxima rodada.
        if acao == "limpo" and etapa == ETAPAS[-1]:
            return {"parar": True, "etapa": "concluido"}
        if acao in ("limpo", "achado"):
            return {"parar": True, "etapa": etapa, "proxima": estado["etapa"]}
        return dict(estado, obsoleto=estado["versao"] != versao)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("modo", choices=("auto", "git", "branch", "ponto"))
    cli.add_argument("acao", choices=("abrir", "reiniciar", "reservar", "vincular",
                                      "liberar", "limpo", "achado",
                                      "planejar", "passou", "falhou"))
    cli.add_argument("--impacto", choices=("restrito", "critico", "incerto"))
    cli.add_argument("--ambiente", default="")
    cli.add_argument("--grupo", default="")
    cli.add_argument("--refazer", action="store_true")
    cli.add_argument("--base", default="")
    cli.add_argument("--tarefa", default="")
    cli.add_argument("--retomar-sem-tarefa", action="store_true")
    cli.add_argument("--cobertura-completa", choices=ETAPAS)
    cli.add_argument("--token")
    cli.add_argument("--dispatch")
    cli.add_argument("--revisor", choices=ETAPAS[1:])
    cli.add_argument("--pendencia", action="append", default=[], metavar="REFERENCIA")
    cli.add_argument("--rechecagem", action="append", default=[],
                     choices=("mantido", "resolvido", "refutado", "fora-do-escopo", "duplicado"))
    try:
        print(json.dumps(executar(cli.parse_args())))
    except (ValueError, OSError, sqlite3.Error, subprocess.CalledProcessError) as erro:
        sys.exit(f"Revisão pendente: {erro}")
