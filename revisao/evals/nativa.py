"""Testes da proteção da /code-review interna, com HOME temporário."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/nativa.py"


class Nativa(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.casa = Path(temp.name) / "casa"
        self.repo = Path(temp.name) / "repo"
        self.casa.mkdir()
        self.repo.mkdir()

    def skill(self, config, pasta="code-review", nome="code-review"):
        alvo = config / "skills" / pasta
        alvo.mkdir(parents=True)
        (alvo / "SKILL.md").write_text(f"---\nname: {nome}\n---\ntexto\n")
        return alvo

    def rodar(self, codigo=0, **extra):
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"}
        env.update(HOME=str(self.casa), **extra)
        saida = subprocess.run([sys.executable, SCRIPT], cwd=self.repo, env=env,
                               capture_output=True, text=True)
        self.assertEqual(saida.returncode, codigo, saida.stderr)
        return json.loads(saida.stdout)

    def test_sem_intrusa_nao_muda_nada(self):
        outra = self.skill(self.casa / ".claude", "revisao", "revisao")
        self.assertEqual(self.rodar(), dict(livre=True, movidas=[], projeto=[]))
        self.assertTrue(outra.exists())
        self.assertFalse((self.casa / ".claude/skills-desativadas").exists())

    def test_move_pessoais_sem_apagar(self):
        perfil = self.casa / ".orca/claude-profiles/a/home"
        avulso = self.casa / "avulso"
        itens = [self.skill(self.casa / ".claude"), self.skill(perfil, "outra-pasta"),
                 self.skill(avulso)]
        comando = self.casa / ".claude/commands/code-review.md"
        comando.parent.mkdir()
        comando.write_text("texto")
        resposta = self.rodar(CLAUDE_CONFIG_DIR=str(avulso))
        self.assertEqual(len(resposta["movidas"]), 4)
        for item in [*itens, comando]:
            self.assertFalse(item.exists())
        for movida in resposta["movidas"]:
            self.assertTrue(Path(movida["para"]).exists())
        self.assertEqual(self.rodar()["movidas"], [])

    def test_link_preserva_original(self):
        original = self.skill(self.casa / ".agents")
        link = self.casa / ".claude/skills/code-review"
        link.parent.mkdir(parents=True)
        link.symlink_to(original)
        self.rodar()
        self.assertFalse(link.is_symlink())
        self.assertTrue((original / "SKILL.md").exists())

    def test_perfis_com_pasta_compartilhada(self):
        self.skill(self.casa / ".claude")
        perfil = self.casa / ".orca/claude-profiles/a/home"
        perfil.mkdir(parents=True)
        (perfil / "skills").symlink_to(self.casa / ".claude/skills")
        self.assertEqual(len(self.rodar()["movidas"]), 1)

    def test_projeto_so_informa(self):
        item = self.skill(self.repo / ".claude")
        resposta = self.rodar(codigo=1)
        self.assertEqual(resposta, dict(livre=False, movidas=[], projeto=[str(item)]))
        self.assertTrue(item.exists())


if __name__ == "__main__":
    unittest.main()
