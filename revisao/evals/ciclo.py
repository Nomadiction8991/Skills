"""Testes de integração do coordenador com Git e processos independentes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/ciclo.py"


class Ciclo(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name) / "repo"
        self.repo.mkdir()
        self.env = dict(os.environ)
        self.estado = self.repo.parent / "estado.json"
        self.git("init", "-q", "-b", "main")
        self.arquivo = self.repo / "a"
        self.arquivo.write_text("antes")
        self.commit()
        self.git("checkout", "-qb", "feature")
        self.arquivo.write_text("depois")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, env=self.env)

    def commit(self):
        self.git("add", ".")
        self.git("-c", "user.name=Teste", "-c", "user.email=t@example.org",
                 "commit", "--no-gpg-sign", "-qm", "teste")

    def chamar(self, acao="abrir", anterior=None, *opcoes, erro=False, confirmar=True):
        cmd = [sys.executable, str(SCRIPT), acao, "--base", "main", *opcoes, "--estado", str(self.estado)]
        if acao == "limpo" and anterior and confirmar:
            cmd += ["--cobertura-completa", anterior["etapa"]]
        proc = subprocess.run(cmd, cwd=self.repo, env=self.env, capture_output=True, text=True, encoding="utf-8")
        if erro:
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("Revisão pendente", proc.stderr)
            return
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def planejar(self, atual, impacto="restrito", grupo="pedidos", ambiente="teste", *extra):
        return self.chamar("planejar", atual, "--impacto", impacto, "--grupo", grupo,
                           "--ambiente", ambiente, *extra)

    def com_testes(self, atual, *base):
        plano = self.chamar("planejar", atual, *base, "--impacto", "restrito",
                            "--ambiente", "teste", "--grupo", "pedidos")
        if plano["plano"] == "executar":
            return self.chamar("passou", plano, *base)
        return plano

    def ate_claude(self):
        for _ in range(2):
            self.chamar("limpo", self.com_testes(self.chamar()))
        return self.chamar()

    def avancar_main(self, texto="novo", arquivo="da-main"):
        self.git("switch", "-q", "main")
        (self.repo / arquivo).write_text(texto)
        self.commit()
        self.git("switch", "-q", "feature")
        self.git("-c", "user.name=T", "-c", "user.email=t@example.org", "rebase", "-q", "main")

    def escopo(self, *args):
        cmd = [sys.executable, str(SCRIPT.with_name("escopo.py")), *args]
        env = {k: v for k, v in self.env.items() if not k.startswith("ORCA_")}
        return json.loads(subprocess.check_output(cmd, cwd=self.repo, env=env))

    def pistas(self, *args):
        cmd = [sys.executable, str(SCRIPT.with_name("pistas.py")), *args]
        saida = subprocess.check_output(cmd, cwd=self.repo, env=self.env)
        return {(camada, nome): pontos for camada, nome, pontos in
                (json.loads(linha) for linha in saida.splitlines())}

    def test_pistas_camadas(self):
        self.arquivo.write_text("status = 1\nrestoreStock()\n")
        self.commit()
        self.arquivo.write_text("status = 2\nrestoreStock()\n")
        self.git("add", "a")
        self.arquivo.write_text("status = 1\nrestoreStock()\n")
        (self.repo / "arquivo [1]").write_text("registro.save()\n")
        (self.repo / "atalho").symlink_to("a")
        antes = self.git("status", "--porcelain")
        pistas = self.pistas("--base", "main")
        self.assertEqual(pistas["commits", "a"]["reversao"], ["+2"])
        for camada in ("stage", "local"):
            self.assertEqual(pistas[camada, "a"]["estado"], ["-1", "+1"])
            self.assertEqual(pistas[camada, "a"]["reversao"], ["=2"])
        self.assertEqual(pistas["novo", "arquivo [1]"]["gravacao"], ["+1"])
        self.assertEqual(pistas["novo", "atalho"], "conferir manualmente")
        self.assertEqual(antes, self.git("status", "--porcelain"))

    def test_pistas_exclusao_e_binario(self):
        self.arquivo.write_text("request.validate()\n")
        self.commit()
        self.arquivo.unlink()
        (self.repo / "dados").write_bytes(b"\x00request.validate()")
        pistas = self.pistas("--base", "main")
        self.assertEqual(pistas["local", "a"]["entrada"], ["-1"])
        self.assertEqual(pistas["novo", "dados"], "conferir binário")

    def test_filha_empilhada(self):
        for i in range(12):
            (self.repo / f"local{i}").write_text("base")
        self.commit()
        pai = self.git("rev-parse", "HEAD").decode().strip()
        self.git("switch", "-qc", "filha2")
        for i in range(3):
            (self.repo / f"commit{i}").write_text("filha")
            self.commit()
        self.git("switch", "-q", "feature")
        (self.repo / "so-pai").write_text("novo")
        self.commit()
        self.git("switch", "-q", "filha2")
        for i in range(12):
            (self.repo / f"local{i}").write_text("edicao")
        for i in range(3):
            (self.repo / f"stage{i}").write_text("stage")
            self.git("add", f"stage{i}")
        (self.repo / "novo arquivo").write_text("novo")
        e = self.escopo()
        self.assertEqual(e["pai"], "refs/heads/feature")
        self.assertEqual(e["inicio"], pai)
        self.assertEqual(len(e["commits"]), 3)
        self.assertEqual(e["commitados"], ["commit0", "commit1", "commit2"])
        self.assertEqual(e["stage"], ["stage0", "stage1", "stage2"])
        self.assertEqual(len(e["locais"]), 12)
        self.assertEqual(e["novos"], ["novo arquivo"])

    def test_irma_da_feature(self):
        self.commit()
        self.git("checkout", "-qb", "filha2")
        self.arquivo.write_text("filha2")
        self.commit()
        self.git("checkout", "-q", "main")
        self.git("checkout", "-qb", "filha3")
        (self.repo / "irma").write_text("filha3")
        self.commit()
        self.git("remote", "add", "origin", ".")
        self.git("update-ref", "refs/remotes/origin/filha3", "HEAD")
        self.git("branch", "-u", "origin/filha3")
        e = self.escopo()
        self.assertEqual(e["pai"], "refs/heads/main")
        self.assertEqual(e["commitados"], ["irma"])
        self.assertEqual(len(e["commits"]), 1)

    def test_auto_camadas_e_versao(self):
        self.commit()
        self.arquivo.write_text("indice")
        self.git("add", "a")
        self.arquivo.write_text("antes")
        e = self.escopo()
        for camada in ("commitados", "stage", "locais"):
            self.assertEqual(e[camada], ["a"])
        base = ("--base", e["pai"])
        inicio = self.chamar("abrir", None, *base)
        self.arquivo.write_text("mudou")
        self.chamar("limpo", inicio, *base, erro=True)
        novo = self.chamar("abrir", None, *base)
        self.git("add", "a")
        self.chamar("limpo", novo, *base, erro=True)
        self.assertEqual(self.escopo("--base", "main")["fonte"], "informada")

    def test_pai_explicito_e_raiz(self):
        self.commit()
        self.git("checkout", "-qb", "irmã", "main")
        self.assertEqual(self.escopo()["pai"], "refs/heads/main")
        self.git("checkout", "-q", "main")
        self.assertIsNone(self.escopo()["pai"])

    def test_quinta_versao_e_falha(self):
        for n in range(1, 6):
            self.arquivo.write_text(str(n))
            plano = self.planejar(self.chamar())
            self.assertEqual(plano["testes"]["contador"], n)
            self.assertEqual(plano["testes"]["tipo"], "completa" if n == 5 else "direcionada")
            self.assertEqual(plano["plano"], "executar")
            if n < 5:
                pronto = self.chamar("passou", plano)
                rever = ["--rechecagem", "mantido"] if n > 1 else []
                self.chamar("achado", pronto, "--pendencia", "a:1 falta rota", *rever)
                repetido = self.planejar(self.chamar())
                self.assertEqual(repetido["plano"], "reutilizar")
                self.assertEqual(repetido["testes"]["contador"], n)
        falhou = self.chamar("falhou", plano)
        self.chamar("limpo", falhou, "--rechecagem", "resolvido", erro=True)
        repetido = self.planejar(self.chamar())
        self.assertEqual(repetido["plano"], "executar")
        self.assertEqual(repetido["testes"]["contador"], 5)
        self.arquivo.write_text("corrigido")
        completa = self.planejar(self.chamar())
        self.assertEqual(completa["testes"]["tipo"], "completa")
        ok = self.chamar("passou", completa)
        self.assertEqual(ok["testes"]["contador"], 0)
        self.arquivo.write_text("outro")
        primeira = self.planejar(self.chamar())
        self.assertEqual(primeira["testes"]["contador"], 1)
        self.assertEqual(primeira["testes"]["tipo"], "direcionada")

    def test_cache_grupo_ambiente_e_risco(self):
        ok = self.com_testes(self.chamar())
        for grupo, ambiente in [("lojas", "teste"), ("lojas", "teste2")]:
            plano = self.planejar(ok, "restrito", grupo, ambiente)
            self.assertEqual(plano["plano"], "executar")
            self.assertEqual(plano["testes"]["contador"], 1)
            ok = self.chamar("passou", plano)
        completo = self.planejar(ok, "critico", "lojas", "teste2")
        self.assertEqual(completo["testes"]["tipo"], "completa")
        self.assertEqual(completo["plano"], "executar")
        ok = self.chamar("passou", completo)
        self.assertEqual(ok["testes"]["contador"], 0)
        cache = self.planejar(ok, "restrito", "outro", "teste2")
        self.assertEqual(cache["plano"], "reutilizar")
        forcado = self.planejar(cache, "restrito", "outro", "teste2", "--refazer")
        self.assertEqual(forcado["plano"], "executar")
        self.assertEqual(forcado["testes"]["tipo"], "completa")

    def test_incerteza_interrupcao_e_mudanca(self):
        for risco, grupo in [("incerto", "pedidos"), ("restrito", "")]:
            self.arquivo.write_text(risco)
            plano = self.planejar(self.chamar(), risco, grupo)
            self.assertEqual(plano["testes"]["tipo"], "completa")
            self.chamar("limpo", plano, erro=True)
            novo = self.planejar(self.chamar())
            self.assertEqual(novo["plano"], "executar")
            self.assertEqual(novo["testes"]["tipo"], "completa")
            self.arquivo.write_text("mudou")
            self.chamar("passou", novo, erro=True)

    def test_claude_reserva_com_aprovacao_completa_do_contexto(self):
        inicial = self.planejar(self.chamar(), "critico")
        self.assertEqual(inicial["plano"], "executar")
        self.chamar("limpo", self.chamar("passou", inicial))
        for etapa in ("independente", "claude"):
            aberta = self.chamar()
            plano = self.planejar(aberta, "restrito", etapa)
            self.assertEqual(plano["etapa"], etapa)
            self.assertEqual(plano["plano"], "reutilizar")
            self.assertEqual(plano["testes"]["tipo"], "completa")
            self.chamar("passou", plano, erro=True)
            if etapa != "claude":
                self.chamar("limpo", plano)
        reserva = self.chamar("reservar", plano, "--revisor", "claude")
        self.assertEqual(reserva["dispatch"], "reservado")

    def test_claude_exige_completa_e_reutiliza_apos_conclusao(self):
        final = self.ate_claude()
        self.chamar("reservar", final, "--revisor", "claude", erro=True)
        plano = self.planejar(final)
        self.assertEqual(plano["plano"], "executar")
        self.assertEqual(plano["testes"]["tipo"], "completa")
        self.chamar("reservar", plano, "--revisor", "claude", erro=True)
        ok = self.chamar("passou", plano)
        reserva = self.chamar("reservar", ok, "--revisor", "claude")
        ativo = self.chamar("vincular", reserva, "--dispatch", "final")
        self.chamar("limpo", ativo, "--dispatch", "final")
        novo = self.planejar(self.chamar())
        self.assertEqual(novo["etapa"], "contexto")
        self.assertEqual(novo["plano"], "reutilizar")
        self.assertEqual(novo["testes"]["contador"], 0)

    def test_recibo_nao_autoriza_outro_agente(self):
        atual = self.chamar()
        recibo = self.chamar("limpo", self.com_testes(atual))
        self.assertEqual(recibo, dict(parar=False, etapa="contexto", proxima="independente"))
        recibo = self.chamar("limpo", self.com_testes(self.chamar()))
        self.assertEqual(recibo, dict(parar=False, etapa="independente", proxima="claude"))
        # Avançar exige abrir outra rodada: o recibo não deixa pular direto para o revisor.
        self.chamar("reservar", atual, "--revisor", "independente", erro=True)
        self.chamar("limpo", atual, erro=True)

    def test_correcao_nao_libera_proxima_etapa(self):
        self.chamar("limpo", self.com_testes(self.chamar()))
        atual = self.chamar()
        recibo = self.chamar("achado", atual, "--pendencia", "stage a:1 falta rota")
        self.assertEqual(recibo, dict(parar=True, etapa="independente", proxima="independente"))
        self.arquivo.write_text("corrigido")
        nova = self.chamar()
        self.assertEqual(nova["etapa"], "independente")
        self.chamar("reservar", nova, "--revisor", "claude", erro=True)
        self.chamar("limpo", nova, erro=True)

    def test_retomada_e_conclusao(self):
        antes = self.git("status", "--porcelain")
        for etapa in ["contexto", "independente", "claude"]:
            for resultado in (["limpo"] if etapa == "claude" else ["achado", "limpo"]):
                atual = self.chamar()
                self.assertEqual(atual["etapa"], etapa)
                atual = self.com_testes(atual)
                opcoes = []
                if etapa == "claude":
                    self.chamar("limpo", atual, erro=True)
                    opcoes = ["--dispatch", resultado]
                    atual = self.chamar("vincular", self.chamar("reservar", atual, "--revisor", "claude"), *opcoes)
                    self.assertEqual(atual, self.chamar())
                if resultado == "achado":
                    opcoes += ["--pendencia", "local a:1 entrada ignorada"]
                elif atual["pendencias"]:
                    opcoes += ["--rechecagem", "resolvido"]
                fim = self.chamar(resultado, atual, *opcoes)
                self.chamar(resultado, atual, *opcoes, erro=True)
        self.assertEqual(fim["etapa"], "concluido")
        self.assertEqual(self.chamar()["etapa"], "contexto")
        self.assertEqual(antes, self.git("status", "--porcelain"))

    def test_claude_so_depois_de_independente_limpo(self):
        atual = self.chamar()
        for etapa in ("contexto", "independente"):
            self.chamar("reservar", atual, "--revisor", "claude", erro=True)
            self.chamar("achado", atual, "--pendencia", "menor a:1")
            parado = self.com_testes(self.chamar())
            self.assertEqual(self.chamar()["etapa"], etapa)
            self.chamar("reservar", parado, "--revisor", "claude", erro=True)
            self.chamar("limpo", parado, "--rechecagem", "mantido", erro=True)
            self.chamar("limpo", parado, "--rechecagem", "duplicado", erro=True)
            self.chamar("limpo", parado, "--rechecagem", "refutado")
            atual = self.chamar()
        self.assertEqual(atual["etapa"], "claude")
        self.chamar("reservar", atual, erro=True)
        reserva = self.chamar("reservar", self.com_testes(atual), "--revisor", "claude")
        ativo = self.chamar("vincular", reserva, "--dispatch", "final1")
        self.chamar("achado", ativo, "--dispatch", "final1", "--pendencia", "a:1 saldo")
        self.chamar("reservar", self.chamar(), "--revisor", "claude", erro=True)
        self.arquivo.write_text("corrigido")
        revisao = self.chamar()
        self.assertEqual(revisao["etapa"], "independente")
        self.assertEqual(revisao["pendencias"], ["a:1 saldo"])
        self.chamar("reservar", revisao, "--revisor", "claude", erro=True)
        self.chamar("limpo", self.com_testes(revisao), "--rechecagem", "resolvido")
        liberado = self.chamar()
        self.assertEqual(liberado["etapa"], "claude")
        self.chamar("reservar", self.com_testes(liberado), "--revisor", "claude")

    def test_falha_local_antes_da_reserva_final(self):
        atual = self.ate_claude()
        self.chamar("achado", atual, "--pendencia", "teste falhou")
        parado = self.chamar()
        self.chamar("reservar", parado, "--revisor", "claude", erro=True)
        self.chamar("limpo", parado, "--rechecagem", "resolvido", erro=True)
        self.assertIsNone(self.chamar()["dispatch"])

    def test_dispatch_claude_obsoleto(self):
        atual = self.ate_claude()
        reserva = self.chamar("reservar", self.com_testes(atual), "--revisor", "claude")
        ativo = self.chamar("vincular", reserva, "--dispatch", "velho")
        self.arquivo.write_text("outra versao")
        self.assertTrue(self.chamar()["obsoleto"])
        self.chamar("limpo", ativo, "--dispatch", "velho", erro=True)
        livre = self.chamar("liberar", ativo, "--dispatch", "velho")
        self.assertEqual(livre["etapa"], "independente")

    def test_rechecagem_em_outra_sessao(self):
        primeiro = self.chamar()
        self.chamar("achado", primeiro, erro=True)
        refs = ["local a:1 entrada ignorada", "local a:2 retorno falso"]
        self.chamar("achado", primeiro, "--pendencia", refs[0], "--pendencia", refs[1])
        nova = self.com_testes(self.chamar())
        self.assertEqual(nova["pendencias"], refs)
        self.chamar("limpo", nova, erro=True)
        self.arquivo.write_text("correcao parcial")
        nova = self.com_testes(self.chamar())
        self.assertEqual(nova["pendencias"], refs)
        revisao = ["--rechecagem", "resolvido", "--rechecagem", "mantido"]
        self.chamar("limpo", nova, *revisao, erro=True)
        self.chamar("achado", nova, *revisao, erro=True)
        self.chamar("achado", nova, *revisao, "--pendencia", refs[1])
        parcial = self.chamar()
        self.assertEqual(parcial["pendencias"], refs[1:])
        self.assertEqual(parcial["etapa"], "contexto")
        self.chamar("limpo", self.com_testes(parcial), "--rechecagem", "refutado")
        fim = self.chamar()
        self.assertEqual(fim["pendencias"], [])
        self.assertEqual(fim["etapa"], "independente")

    def test_fora_do_escopo_na_mesma_versao(self):
        externo = "local a:1 perda de historico"
        atual = "local a:2 falha no bloqueio"
        self.chamar("achado", self.chamar(), "--pendencia", externo, "--pendencia", atual)
        rodada = self.com_testes(self.chamar())
        excluir = ["--rechecagem", "fora-do-escopo"]
        self.chamar("limpo", rodada, *excluir, erro=True)
        self.chamar("limpo", rodada, *excluir, "--rechecagem", "mantido", erro=True)
        self.chamar("achado", rodada, *excluir, "--rechecagem", "mantido", "--pendencia", atual)
        seguinte = self.com_testes(self.chamar())
        self.assertEqual(seguinte["pendencias"], [atual])
        self.chamar("limpo", seguinte, *excluir)
        fim = self.chamar()
        self.assertEqual(fim["pendencias"], [])
        self.assertEqual(fim["etapa"], "independente")

    def test_alteracao_durante_analise(self):
        novo = self.repo / "arquivo novo"
        self.chamar("limpo", self.com_testes(self.chamar()))
        atual = self.chamar()
        for mudar in [lambda: novo.write_text("1"), lambda: novo.write_text("2"),
                      lambda: self.arquivo.write_text("3")]:
            mudar()
            self.chamar("limpo", atual, erro=True)
            atual = self.chamar()
            self.assertEqual(atual["etapa"], "contexto")
        self.assertEqual(self.chamar("reiniciar", atual)["etapa"], "contexto")

    def test_retoma_por_worktree_com_base_e_tarefa_novas(self):
        self.commit()
        base = ("--base", "main")
        self.chamar("achado", self.chamar("abrir", None, *base),
                    *base, "--pendencia", "HEAD a:1 falha")
        self.avancar_main()
        outra = self.chamar("abrir", None, "--base", "refs/heads/main", "--tarefa", "!168")
        self.assertEqual(outra["pendencias"], ["HEAD a:1 falha"])
        self.assertEqual(outra["tarefa"], "!168")
        self.assertEqual(self.chamar("abrir", None, *base), outra)

    def test_base_nova_mantem_etapa_e_refaz_testes(self):
        self.commit()
        base = ("--base", "main")
        pronto = self.com_testes(self.chamar("abrir", None, *base), *base)
        self.chamar("limpo", pronto, *base, confirmar=False, erro=True)
        self.chamar("limpo", pronto, *base, "--cobertura-completa", "independente", confirmar=False, erro=True)
        self.chamar("limpo", pronto, *base)
        self.avancar_main()
        nova = self.chamar("abrir", None, *base)
        self.assertEqual(nova["etapa"], "independente")
        plano = self.chamar("planejar", nova, *base, "--impacto", "restrito", "--ambiente", "teste",
                            "--grupo", "pedidos")
        self.assertEqual(plano["plano"], "executar")
        self.avancar_main("mudou", "a2")
        self.chamar("passou", plano, *base, erro=True)

    def test_stage_e_commit_preservam_etapa_e_testes(self):
        self.commit()
        (self.repo / "novo").write_text("1")
        self.arquivo.write_text("local")
        base = ("--base", "main")
        pronto = self.com_testes(self.chamar("abrir", None, *base), *base)
        self.chamar("limpo", pronto, *base)
        for mudar in (lambda: self.git("add", "."), self.commit):
            mudar()
            nova = self.chamar("abrir", None, *base)
            self.assertEqual(nova["etapa"], "independente")
            nova = self.com_testes(nova, *base)
            self.assertEqual(nova["plano"], "reutilizar")
        for mudar in (lambda: self.arquivo.write_text("outro"), lambda: self.arquivo.chmod(0o755),
                      self.arquivo.unlink):
            mudar()
            self.chamar("limpo", nova, *base, erro=True)
            nova = self.chamar("abrir", None, *base)
            self.assertEqual(nova["etapa"], "contexto")

    def test_estado_copiado_errado_ou_de_outra_branch(self):
        self.chamar("achado", self.chamar(), "--pendencia", "a:1 ação")
        certo = self.estado.read_text()
        self.estado.write_text(certo.replace("a:1", "a:2"))
        self.chamar(erro=True)
        for texto in ("[]", "{}", "não é json"):
            self.estado.write_text(texto)
            self.chamar(erro=True)
        # Reformatar o JSON não altera o conteúdo.
        self.estado.write_text(json.dumps(json.loads(certo), indent=2))
        self.assertEqual(self.chamar()["pendencias"], ["a:1 ação"])
        self.git("switch", "-qc", "outra")
        self.chamar(erro=True)

    def test_pagina_por_branch(self):
        def pagina(*args):
            saida = subprocess.check_output([sys.executable, str(SCRIPT), *args], cwd=self.repo, env=self.env)
            return json.loads(saida)["pagina"]
        vistas = {pagina("pagina")}
        for nome in ("a/b", "a-b"):
            self.git("switch", "-qc", nome)
            vistas.add(pagina("pagina"))
        self.assertEqual(len(vistas), 3)
        self.assertFalse(self.estado.exists())

    def test_principal_sem_pai_usa_head(self):
        self.git("stash", "-q")
        self.git("switch", "-q", "main")
        self.arquivo.write_text("local")
        aberta = self.chamar("abrir", None, "--base", "HEAD")
        self.assertEqual(aberta["etapa"], "contexto")
        self.arquivo.write_text("outro")
        self.chamar("achado", aberta, "--base", "HEAD", "--pendencia", "a:1 x", erro=True)

    def test_estado_vem_da_branch_inteira(self):
        sha = self.git("rev-parse", "main").decode().strip()
        aberta = self.chamar()
        self.assertEqual(self.chamar("abrir", None, "--base", sha), aberta)
        self.chamar("abrir", None, "--base", "", erro=True)

    def test_dispatch_obsoleto(self):
        self.chamar("limpo", self.com_testes(self.chamar()))
        etapa = self.com_testes(self.chamar())
        reserva = self.chamar("reservar", etapa, "--revisor", "independente")
        self.arquivo.write_text("mudou")
        ativo = self.chamar("vincular", reserva, "--dispatch", "123")
        self.assertTrue(self.chamar()["obsoleto"])
        self.chamar("limpo", ativo, "--dispatch", "123", erro=True)
        self.chamar("liberar", ativo, "--dispatch", "456", erro=True)
        livre = self.chamar("liberar", ativo, "--dispatch", "123")
        self.assertFalse(livre["dispatch"])
        self.assertEqual(livre["etapa"], "independente")

    def test_proibe_estado_no_projeto(self):
        self.estado = self.repo / "estado.json"
        self.chamar(erro=True)
        self.assertFalse(self.estado.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
