"""Memória local de revisões. Nenhum acesso à rede ou escrita no repositório."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
from urllib.parse import urlsplit
import unicodedata


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args],
                                   stderr=subprocess.DEVNULL).decode().strip()


def projeto():
    url = git("remote", "get-url", "origin")
    if "://" not in url:
        url = re.sub(r"^(?:[^@/]+@)?([^/:]+):", r"ssh://\1/", url)
    parsed = urlsplit(url)
    caminho = parsed.path.strip("/").removesuffix(".git")
    if (parsed.scheme not in ("https", "ssh", "http", "git") or not parsed.hostname
            or not re.fullmatch(r"[\w.-]+(?:/[\w.-]+)+", caminho)
            or any(p in (".", "..") for p in caminho.split("/"))):
        raise ValueError("Origin sem identificação de projeto confiável")
    host = parsed.hostname.lower()
    if parsed.port and parsed.port != {"https": 443, "http": 80, "ssh": 22, "git": 9418}[parsed.scheme]:
        host += f":{parsed.port}"
    return host, caminho.lower()


def conectar():
    raiz = Path(git("rev-parse", "--show-toplevel")).resolve()
    pasta = (Path(os.getenv("XDG_STATE_HOME") or Path.home() / ".local/state") / "revisao").resolve()
    banco = pasta / "memoria.sqlite3"
    if raiz in banco.parents or banco.is_symlink():
        raise ValueError("Memória precisa ficar fora do projeto")
    os.umask(0o077)
    pasta.mkdir(parents=True, exist_ok=True, mode=0o700)
    db = sqlite3.connect(banco)
    db.execute("CREATE TABLE IF NOT EXISTS autores(host TEXT PRIMARY KEY, usuario TEXT, id INTEGER)")
    db.execute("""CREATE TABLE IF NOT EXISTS notas(
        projeto TEXT, mr INTEGER, nota INTEGER, usuario TEXT, revisao TEXT,
        estado TEXT, termos TEXT, pergunta TEXT, prova TEXT,
        PRIMARY KEY(projeto, mr, nota))""")
    db.execute("""CREATE TABLE IF NOT EXISTS separacoes(
        id INTEGER PRIMARY KEY AUTOINCREMENT, projeto TEXT NOT NULL,
        causa TEXT NOT NULL, destino TEXT NOT NULL, prova TEXT NOT NULL,
        UNIQUE(projeto, causa))""")
    return db


def numero(n):
    if type(n) is not int or n < 1:
        raise ValueError("ID deve ser inteiro positivo")
    return n


def curto(valor, limite):
    if (not isinstance(valor, str) or not valor.strip() or len(valor) > limite
            or not valor.isprintable() or re.search(r"https?://|glpat-|PRIVATE.TOKEN|Bearer ", valor, re.I)):
        raise ValueError("Use síntese curta, sem link, credencial ou quebra de linha")
    return valor.strip()


def termos(texto):
    normal = unicodedata.normalize("NFKD", texto.casefold()).encode("ascii", "ignore").decode()
    return set(re.findall(r"[a-z0-9]{3,}", normal))


def instante(data):
    valor = datetime.fromisoformat(data.removesuffix("Z") + ("+00:00" if data.endswith("Z") else ""))
    if valor.tzinfo is None:
        raise ValueError("Data sem fuso horário")
    return valor.astimezone(timezone.utc)


def aprender(db, host, projeto_id, usuario, autor_id, registros):
    if not usuario:
        raise ValueError("Identifique primeiro o revisor do servidor")
    atualizadas = 0
    for item in registros:
        if not isinstance(item, dict):
            raise ValueError("Cada registro deve ser um objeto")
        if item.get("system") is not False or item.get("bot") is not False:
            continue
        if curto(item["usuario"], 100).casefold() != usuario:
            continue
        conta = numero(item["autor_id"])
        if autor_id is not None and conta != autor_id:
            raise ValueError("ID do revisor divergente ou ausente")
        if autor_id is None:
            db.execute("UPDATE autores SET id=? WHERE host=?", (conta, host))
            autor_id = conta
        mr, nota = numero(item["mr"]), numero(item["nota"])
        estado = item["estado"]
        if estado not in ("confirmada", "hipotese", "refutada", "retirada"):
            raise ValueError("Estado desconhecido")
        dados = (projeto_id, mr, nota, usuario, curto(item["revisao"], 64), estado,
                 curto(item["termos"], 180), curto(item["pergunta"], 280), curto(item["prova"], 180))
        anterior = db.execute("SELECT * FROM notas WHERE projeto=? AND mr=? AND nota=?",
                              dados[:3]).fetchone()
        quando = instante(dados[4])
        if anterior and anterior[4] != "historico-local" and quando < instante(anterior[4]):
            continue
        if anterior != dados:
            db.execute("INSERT OR REPLACE INTO notas VALUES (?,?,?,?,?,?,?,?,?)", dados)
            atualizadas += 1
    return {"alteradas": atualizadas}


def executar(args):
    host, caminho = projeto()
    projeto_id = host + "/" + caminho
    with conectar() as db:
        db.execute("BEGIN IMMEDIATE")
        usuario, autor_id = db.execute("SELECT usuario,id FROM autores WHERE host=?",
                                       (host,)).fetchone() or (None, None)
        if args.acao == "autor":
            nome = args.usuario.lstrip("@").casefold()
            if not re.fullmatch(r"[a-z0-9_.-]+", nome) or (usuario and usuario != nome):
                raise ValueError("Conta inválida ou diferente da já vinculada")
            if args.id is not None and autor_id not in (None, numero(args.id)):
                raise ValueError("ID diferente do já vinculado")
            autor_id = autor_id or args.id
            db.execute("INSERT OR REPLACE INTO autores VALUES (?,?,?)", (host, nome, autor_id))
            usuario = nome
        meta = dict(projeto=projeto_id, usuario=usuario, autor_id=autor_id)
        if args.acao == "autor":
            return meta
        if args.acao == "fontes":
            rows = db.execute("SELECT nota,revisao,estado FROM notas WHERE projeto=? AND mr=?",
                              (projeto_id, numero(args.mr)))
            return dict(meta, fontes=list(rows))
        if args.acao == "aprender":
            itens = json.load(sys.stdin)
            if not isinstance(itens, list):
                raise ValueError("Envie uma lista JSON")
            return aprender(db, host, projeto_id, usuario, autor_id, itens)
        if args.acao == "esquecer":
            cur = db.execute("DELETE FROM notas WHERE projeto=? AND mr=? AND nota=?",
                             (projeto_id, numero(args.mr), numero(args.nota)))
            return {"apagadas": cur.rowcount}

        if args.acao == "separar":
            causa = curto(args.causa, 280)
            db.execute("""INSERT INTO separacoes(projeto, causa, destino, prova)
                          VALUES (?,?,?,?) ON CONFLICT(projeto, causa) DO UPDATE SET
                          destino=excluded.destino, prova=excluded.prova""",
                       (projeto_id, causa, curto(args.destino, 180), curto(args.prova, 280)))
            registro = db.execute("SELECT id FROM separacoes WHERE projeto=? AND causa=?",
                                  (projeto_id, causa)).fetchone()
            return {"id": registro[0]}
        if args.acao == "desvincular":
            cur = db.execute("DELETE FROM separacoes WHERE projeto=? AND id=?",
                             (projeto_id, numero(args.id)))
            return {"apagadas": cur.rowcount}

        consulta = args.acao == "consultar"
        busca = termos(" ".join(args.temas)) if consulta else set()
        encontrados = []
        for mr, nota, versao, estado, tags, pergunta, prova in db.execute(
                """SELECT mr,nota,revisao,estado,termos,pergunta,prova FROM notas
                   WHERE projeto=? AND usuario=? ORDER BY nota DESC""", (projeto_id, usuario)):
            peso = len(busca & termos(tags))
            if consulta and (estado not in ("confirmada", "refutada") or not peso):
                continue
            dado = dict(mr=mr, nota=nota, revisao=versao, estado=estado, termos=tags,
                        pergunta=pergunta, prova=prova)
            encontrados.append((peso, dado))
        encontrados.sort(key=lambda par: -par[0])
        notas = []
        vistas = set()
        for _, dado in encontrados:
            chave = dado["pergunta"].casefold()
            if consulta and chave in vistas:
                continue
            vistas.add(chave)
            notas.append(dado)
            if consulta and len(notas) == 4:
                break
        registros = db.execute("""SELECT id,causa,destino,prova FROM separacoes
                                  WHERE projeto=? ORDER BY id""", (projeto_id,))
        separacoes = [dict(id=i, causa=c, destino=d, prova=p) for i, c, d, p in registros]
        return dict(meta, notas=notas, separacoes=separacoes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    comandos = parser.add_subparsers(dest="acao", required=True)
    autor = comandos.add_parser("autor")
    autor.add_argument("usuario")
    autor.add_argument("--id", type=int)
    comandos.add_parser("fontes").add_argument("mr", type=int)
    comandos.add_parser("aprender")
    comandos.add_parser("listar")
    separar = comandos.add_parser("separar")
    separar.add_argument("causa")
    separar.add_argument("destino")
    separar.add_argument("prova")
    comandos.add_parser("desvincular").add_argument("id", type=int)
    comandos.add_parser("consultar").add_argument("temas", nargs="+")
    apagar = comandos.add_parser("esquecer")
    apagar.add_argument("mr", type=int)
    apagar.add_argument("nota", type=int)
    try:
        print(json.dumps(executar(parser.parse_args()), ensure_ascii=False))
    except (OSError, OverflowError, ValueError, KeyError, TypeError, sqlite3.Error, subprocess.CalledProcessError):
        sys.exit("Memória indisponível. Confira origin, armazenamento, campos e identidade do autor.")
