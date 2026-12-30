"""Regras das etapas da revisão. Execute na raiz do worktree.

Não guarda nada: lê e atualiza o arquivo temporário de --estado. Quem persiste é o ai-memory.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ETAPAS = ("contexto", "independente", "claude")


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args])


def resumo(dados):
    return hashlib.sha256(dados).hexdigest()[:16]


def identificar():
    """O ciclo pertence à branch, nunca à sessão, tarefa ou SHA da base."""
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("Execute na raiz do worktree")
    branch = os.fsdecode(git("rev-parse", "--abbrev-ref", "HEAD").strip())
    if branch == "HEAD":
        branch = os.fsdecode(git("rev-parse", "HEAD").strip())
    # O sufixo evita que nomes como a/b e a-b caiam na mesma página.
    pagina = "revisao/ciclos/" + re.sub(r"[^a-z0-9]+", "-", branch.lower()).strip("-")[:60]
    pagina += "-" + resumo(os.fsencode(branch))[:6]
    return branch, pagina + ".md"


def resolver(base):
    if not base:
        raise ValueError("Informe --base")
    return git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").strip()


def ler_arquivo(nome):
    arquivo = Path(os.fsdecode(nome))
    if arquivo.is_symlink():
        return b"link\0" + os.readlink(nome)
    if not arquivo.exists():
        return b"ausente"
    if arquivo.is_dir():
        # Submódulo registrado. Repositório solto dentro do projeto termina em barra.
        if nome.endswith(b"/"):
            raise ValueError("Arquivo novo não suportado")
        return b"submodulo\0" + git("-C", os.fsdecode(nome), "rev-parse", "HEAD") + git(
            "-C", os.fsdecode(nome), "status", "--porcelain")
    if not arquivo.is_file():
        raise ValueError("Arquivo novo não suportado")
    resumo = hashlib.sha256()
    with arquivo.open("rb") as entrada:
        for bloco in iter(lambda: entrada.read(65536), b""):
            resumo.update(bloco)
    return (b"x" if arquivo.stat().st_mode & 0o100 else b"-") + resumo.digest()


def fotografar(base):
    """Devolve (conteudo, versao).

    conteudo: resultado final dos arquivos da entrega. Decide a etapa. Commit, stage e
    rebase sem efeito nesses arquivos não o alteram.
    versao: conteudo + árvore de partida + stage diferente do disco. Decide os testes e
    invalida análises em curso.
    """
    diff = ("diff", "--no-ext-diff", "--no-renames", "-z")
    head = git("rev-parse", "HEAD").strip()
    bases = git("merge-base", "--all", resolver(base), head).split()
    if len(bases) != 1:
        raise ValueError("Ancestral comum ambíguo")
    inicio = bases[0]
    if git("ls-files", "-u"):
        raise ValueError("Há conflitos no índice")

    def nomes(*args):
        return set(filter(None, git(*args).split(b"\0")))

    conteudo = hashlib.sha256()
    stage = b""
    caminhos = nomes(*diff, "--name-only", inicio, "--") | nomes(
        "ls-files", "--others", "--exclude-standard", "-z")
    for nome in sorted(caminhos):
        conteudo.update(nome + b"\0" + ler_arquivo(nome) + b"\0")
    divergentes = nomes(*diff, "--name-only", "--cached", "--") & nomes(*diff, "--name-only", "--")
    if divergentes:
        stage = b"".join(linha for linha in git("ls-files", "-s", "-z").split(b"\0")
                         if linha.partition(b"\t")[2] in divergentes)
    arvore = git("rev-parse", os.fsdecode(inicio) + "^{tree}").strip()
    return resumo(conteudo.digest()), resumo(conteudo.digest() + arvore + stage)


def carregar(arquivo, pagina):
    if Path.cwd().resolve() in arquivo.resolve().parents:
        raise ValueError("O arquivo de estado precisa ficar fora do projeto")
    texto = arquivo.read_text(encoding="utf-8").strip() if arquivo.exists() else ""
    if not texto:
        return dict(pagina=pagina, etapa="contexto", dispatch=None, pendencias=[])
    estado = json.loads(texto)
    if not isinstance(estado, dict) or estado.pop("soma", None) != somar(estado):
        raise ValueError("Estado copiado com diferença. Leia a página de novo e copie sem alterar")
    if estado["pagina"] != pagina:
        raise ValueError("Estado de outra branch")
    return estado


def somar(estado):
    return resumo(json.dumps(estado, sort_keys=True, ensure_ascii=False).encode())


def reconciliar(estado, args):
    """Qualquer achado, inclusive menor, repete a etapa."""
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
    ambiente = resumo(args.ambiente.encode())
    grupo = resumo(args.grupo.encode()) if args.grupo.strip() else None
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
    branch, pagina = identificar()
    if args.acao == "pagina":
        return dict(pagina=pagina, branch=branch, worktree=str(Path.cwd()))
    if not args.estado:
        raise ValueError("Informe --estado com um arquivo temporário")
    arquivo = Path(args.estado)
    estado = carregar(arquivo, pagina)
    resposta = aplicar(estado, args, *fotografar(args.base))
    estado["soma"] = somar(estado)
    arquivo.write_text(json.dumps(estado, ensure_ascii=False), encoding="utf-8")
    return resposta


def aplicar(estado, args, conteudo, versao):
    acao = args.acao
    novo = "versao" not in estado
    if acao != "abrir" and not estado.get("aberta"):
        raise ValueError("Abra a etapa antes desta ação")
    mudou = estado.get("versao") != versao
    outro_conteudo = estado.get("conteudo") != conteudo
    ativo = estado["dispatch"]
    etapa = estado["etapa"]
    # Só o conteúdo liberado pelo revisor independente pode chegar ao Claude.
    # Preserve o dispatch antigo até o coordenador reconciliar seu resultado.
    if etapa == "claude" and outro_conteudo and (
        (acao == "abrir" and not ativo) or acao == "liberar"
    ):
        estado["etapa"] = "independente"
    if acao in ("reservar", "limpo"):
        exigir_testes(estado, versao)
    if acao == "abrir":
        estado["aberta"] = True
        # Outro conteúdo após uma etapa limpa invalida a autorização anterior.
        # Correções com pendências continuam na etapa que as encontrou.
        if outro_conteudo and not ativo and not estado["pendencias"] and etapa != "claude":
            estado["etapa"] = "contexto"
        if args.tarefa.strip() and not ativo and estado.get("tarefa") != args.tarefa.strip():
            estado["tarefa"] = args.tarefa.strip()
            mudou = True
        if not novo and (ativo or not mudou):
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
        estado["aberta"] = False
        if acao == "limpo":
            # Depois da última, o próximo ciclo recomeça e pode reutilizar a suíte da mesma versão.
            estado["etapa"] = ETAPAS[(ETAPAS.index(etapa) + 1) % len(ETAPAS)]
    if acao in ("limpo", "achado", "reiniciar", "liberar", "abrir"):
        estado.pop("plano", None)
    if acao != "vincular":
        estado["versao"] = versao
        estado["conteudo"] = conteudo
    if acao == "limpo" and etapa == ETAPAS[-1]:
        return {"parar": True, "etapa": "concluido"}
    if acao in ("limpo", "achado"):
        # Etapa limpa segue sozinha, em outra rodada completa. Achado encerra o pedido.
        return {"parar": acao == "achado", "etapa": etapa, "proxima": estado["etapa"]}
    return dict(estado, obsoleto=estado["versao"] != versao)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("acao", choices=("pagina", "abrir", "reiniciar", "reservar", "vincular",
                                      "liberar", "limpo", "achado",
                                      "planejar", "passou", "falhou"))
    cli.add_argument("--impacto", choices=("restrito", "critico", "incerto"))
    cli.add_argument("--ambiente", default="")
    cli.add_argument("--grupo", default="")
    cli.add_argument("--refazer", action="store_true")
    cli.add_argument("--base", default="")
    cli.add_argument("--tarefa", default="")
    cli.add_argument("--estado", help="arquivo temporário com o estado copiado da página")
    cli.add_argument("--cobertura-completa", choices=ETAPAS)
    cli.add_argument("--dispatch")
    cli.add_argument("--revisor", choices=ETAPAS[1:])
    cli.add_argument("--pendencia", action="append", default=[], metavar="REFERENCIA")
    cli.add_argument("--rechecagem", action="append", default=[],
                     choices=("mantido", "resolvido", "refutado", "fora-do-escopo", "duplicado"))
    try:
        print(json.dumps(executar(cli.parse_args()), ensure_ascii=False))
    except (ValueError, OSError, KeyError, TypeError, AttributeError, subprocess.CalledProcessError) as erro:
        sys.exit(f"Revisão pendente: {erro}")
