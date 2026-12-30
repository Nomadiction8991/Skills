"""Testes do panorama com Git em repositório temporário."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/panorama.py"


class Panorama(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name) / "repo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.commit("base", "inicio")
        self.git("switch", "-qc", "feat/a")
        self.commit("pedido", "cancela pedido")
        self.git("switch", "-qc", "feat/b", "main")
        self.commit("pedido", "outro cancelamento")

    def git(self, *args, pasta=None):
        return subprocess.check_output(["git", "-c", "user.name=T", "-c", "user.email=t@example.org", *args],
                                       cwd=pasta or self.repo, stderr=subprocess.DEVNULL)

    def commit(self, arquivo, assunto):
        (self.repo / arquivo).write_text(assunto)
        self.git("add", ".")
        self.git("commit", "--no-gpg-sign", "-qm", assunto)

    def rodar(self, *args):
        saida = subprocess.check_output([sys.executable, str(SCRIPT), *args], cwd=self.repo, env=os.environ)
        dados = json.loads(saida)
        return dados, {i["branch"]: i for i in dados["branches"]}

    def test_sobreposicao_e_atual_primeiro(self):
        antes = self.git("status", "--porcelain")
        dados, por = self.rodar()
        self.assertEqual(dados["branches"][0]["branch"], "feat/b")
        self.assertEqual(por["feat/a"]["em_comum"], ["pedido"])
        self.assertEqual(por["feat/a"]["assuntos"], ["cancela pedido"])
        self.assertNotIn("main", por)
        self.assertEqual(antes, self.git("status", "--porcelain"))

    def test_trabalho_sem_commit_em_outra_worktree(self):
        outra = self.repo.parent / "outra pasta"
        self.git("worktree", "add", "-q", "-b", "fix/c", str(outra), "main")
        _, por = self.rodar()
        self.assertNotIn("fix/c", por)
        (outra / "pedido").write_text("ainda sem commit")
        _, por = self.rodar()
        self.assertEqual(por["fix/c"]["em_comum"], ["pedido"])
        self.assertEqual((por["fix/c"]["sem_commit"], por["fix/c"]["commits"]), (1, 0))
        self.assertEqual(por["fix/c"]["worktree"], str(outra.resolve()))

    def test_remota_integrada_e_limite(self):
        self.git("update-ref", "refs/remotes/origin/feat/colega", "feat/a")
        self.git("update-ref", "refs/remotes/origin/feat/a", "feat/a")
        self.git("branch", "integrada", "main")
        _, por = self.rodar()
        self.assertEqual(por["feat/colega"]["origem"], "remota")
        self.assertEqual(por["feat/a"]["origem"], "local")
        self.assertNotIn("integrada", por)
        dados, _ = self.rodar("--limite", "1")
        self.assertGreaterEqual(dados["omitidas"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
