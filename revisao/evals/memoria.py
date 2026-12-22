"""Testes da interface usada pelo coordenador, em projetos temporários."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/memoria.py"
NOTA = dict(mr=1, nota=12, usuario="revisor", autor_id=42, bot=False, system=False,
            revisao="2026-03-01T12:00:00Z", estado="confirmada", termos="estoque reversão",
            pergunta="O saldo voltou?", prova="Teste de cancelamento")


class Memoria(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.estado = self.base / "estado"
        self.clone("a", "git@exemplo.test:grupo/projeto.git")
        self.chamar("autor", "@Revisor")

    def clone(self, nome, url):
        self.repo = self.base / nome
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        subprocess.run(["git", "remote", "add", "origin", url], cwd=self.repo, check=True)

    def chamar(self, *args, notas=None, falha=False):
        proc = subprocess.run([sys.executable, SCRIPT, *args], cwd=self.repo,
                              env=dict(os.environ, XDG_STATE_HOME=str(self.estado)),
                              text=True, input=json.dumps(notas), capture_output=True)
        if falha:
            self.assertNotEqual(proc.returncode, 0)
            return
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_clones_e_isolamento(self):
        self.chamar("aprender", notas=[NOTA])
        self.clone("b", "https://user:segredo@exemplo.test/grupo/projeto.git")
        self.assertEqual(len(self.chamar("listar")["notas"]), 1)
        self.chamar("aprender", notas=[dict(NOTA, nota=13)])
        banco = self.estado / "revisao/memoria.sqlite3"
        self.assertNotIn(b"segredo", banco.read_bytes())
        self.assertEqual(banco.stat().st_mode & 0o077, 0)
        self.clone("c", "https://exemplo.test/outro/projeto")
        self.assertEqual(self.chamar("listar")["notas"], [])
        self.assertEqual(self.chamar("esquecer", "1", "12")["apagadas"], 0)
        self.clone("d", "https://outro.test/grupo/projeto")
        self.assertIsNone(self.chamar("listar")["usuario"])
        self.repo = self.base / "a"
        self.assertEqual(self.chamar("esquecer", "1", "12")["apagadas"], 1)
        self.assertEqual(len(self.chamar("listar")["notas"]), 1)

    def test_autoria(self):
        ignoradas = [dict(NOTA, usuario="outro"), dict(NOTA, bot=True), dict(NOTA, system=True)]
        self.assertEqual(self.chamar("aprender", notas=ignoradas)["alteradas"], 0)
        self.chamar("aprender", notas=[dict(NOTA, autor_id=None)], falha=True)
        self.chamar("aprender", notas=[NOTA])
        self.assertEqual(self.chamar("listar")["autor_id"], 42)
        self.chamar("aprender", notas=[dict(NOTA, nota=13), dict(NOTA, autor_id=7)], falha=True)
        self.assertEqual(len(self.chamar("listar")["notas"]), 1)

    def test_edicao(self):
        for esperado in (1, 0):
            self.assertEqual(self.chamar("aprender", notas=[NOTA])["alteradas"], esperado)
        nova = dict(NOTA, estado="refutada", revisao="2026-03-01T12:00:00.123Z")
        self.chamar("aprender", notas=[nova])
        self.assertEqual(self.chamar("aprender", notas=[NOTA])["alteradas"], 0)
        self.assertEqual(self.chamar("fontes", "1")["fontes"], [[12, nova["revisao"], "refutada"]])
        self.assertEqual(self.chamar("consultar", "reversao")["notas"][0]["estado"], "refutada")
        self.chamar("aprender", notas=[dict(nova, estado="retirada")])
        self.assertFalse(self.chamar("consultar", "estoque")["notas"])

    def test_relevancia(self):
        notas = [dict(NOTA, nota=i, pergunta=str(i), termos="estoque") for i in range(1, 7)]
        notas.extend([NOTA, dict(NOTA, nota=14), dict(NOTA, nota=15, estado="hipotese", pergunta="X")])
        self.chamar("aprender", notas=notas)
        busca = self.chamar("consultar", "estoque", "reversao")["notas"]
        self.assertEqual([n["nota"] for n in busca], [14, 6, 5, 4])
        self.assertFalse(self.chamar("consultar", "frete")["notas"])

    def test_separacoes_por_projeto_sem_perfil(self):
        self.clone("b", "git@outro.test:grupo/projeto.git")
        causa = "Excluir categoria apaga itens antigos"
        self.assertEqual(self.chamar("consultar", "categoria")["separacoes"], [])
        self.chamar("separar", causa, "fix/a", "Bearer segredo", falha=True)
        registro = self.chamar("separar", causa, "fix/a", "Patch identificado")
        self.assertEqual(self.chamar("separar", causa, "TT-42", "Usuário confirmou"), registro)
        self.chamar("separar", "Categoria de outra loja", "TT-42", "Outro caso")
        self.clone("c", "https://outro.test/grupo/projeto.git")
        itens = self.chamar("consultar", "outro-tema")["separacoes"]
        self.assertEqual(len(itens), 2)
        self.assertEqual(itens[0], dict(registro, causa=causa, destino="TT-42",
                                        prova="Usuário confirmou"))
        chave = str(registro["id"])
        self.clone("d", "https://outro.test/grupo/outro.git")
        self.assertEqual(self.chamar("listar")["separacoes"], [])
        self.assertEqual(self.chamar("desvincular", chave)["apagadas"], 0)
        self.repo = self.base / "b"
        self.assertEqual(self.chamar("desvincular", chave)["apagadas"], 1)
        self.assertEqual(self.chamar("listar")["separacoes"], itens[1:])

    def test_privacidade(self):
        self.chamar("aprender", notas=[dict(NOTA, prova="Bearer segredo")], falha=True)
        self.estado = self.repo / "dados"
        self.chamar("listar", falha=True)
        self.assertFalse(self.estado.exists())


if __name__ == "__main__":
    unittest.main()
