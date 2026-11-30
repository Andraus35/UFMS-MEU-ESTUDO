"""PP-14 (E74): nenhum e-mail pessoal em arquivo versionado fora de uma lista fechada de exceções. Os endereços de teste são montados em tempo de execução
(`end()`), para este arquivo não criar ocorrência literal no repositório público."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import email_gate as eg  # noqa: E402


def end(local="fulano.teste", dominio="gm" + "ail.com"):
    return local + "@" + dominio


class Repo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        self.exc = {}
        self.escreve("a.md", "texto sem e-mail; institucional sac@ufms.br, sistema notifications@github.com, exemplo x@example.com e mascarado f***@gm" + "ail.com\n")
        self.config()

    def tearDown(self):
        self.tmp.cleanup()

    def escreve(self, rel, txt):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(txt, encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True)

    def config(self):
        self.escreve("config/emails_excecoes.json", json.dumps({"excecoes": self.exc}))

    def falhas(self):
        return eg.verificar(self.root)[0]


class ScanTests(Repo):
    def test_sem_email_pessoal_passa(self):
        self.assertEqual(self.falhas(), [])

    def test_institucional_sistema_exemplo_e_mascarado_nao_contam(self):
        ach = eg.ocorrencias(self.root)
        self.assertEqual(ach, {})

    def test_email_pessoal_decorativo_reprova_e_nao_vaza_o_endereco(self):  # contraprova
        self.escreve("docs/x.md", f"a conta {end()} abriu\n")
        f = self.falhas()
        self.assertEqual(len(f), 1)
        self.assertIn("docs/x.md", f[0])
        self.assertNotIn(end(), f[0])
        self.assertIn("f***@" + "gm" + "ail.com", f[0])

    def test_outros_provedores_de_consumo_reprovam(self):
        for dom in ("hot" + "mail.com", "out" + "look.com", "yah" + "oo.com.br", "icl" + "oud.com"):
            self.escreve("docs/y.md", f"x {end('pessoa', dom)}\n")
            self.assertTrue(self.falhas(), dom)

    def test_dominio_institucional_nao_reprova(self):
        self.escreve("docs/y.md", "contato servidor@ufms.br e ufms@fapec.org\n")
        self.assertEqual(self.falhas(), [])

    def test_maiusculas_tambem_contam(self):
        self.escreve("docs/y.md", end().upper() + "\n")
        self.assertTrue(self.falhas())

    def test_arquivo_binario_ou_nao_utf8_e_ignorado(self):
        (self.root / "b.bin").write_bytes(b"\xff\xfe\x00" + end().encode())
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True)
        self.assertEqual(self.falhas(), [])

    def test_so_arquivo_versionado_conta(self):
        (self.root / "solto.md").write_text(end(), encoding="utf-8")  # não adicionado ao git
        self.assertEqual(self.falhas(), [])


class ExcecaoTests(Repo):
    def setUp(self):
        super().setUp()
        self.escreve("scripts/hook.py", f'CONTA = "{end()}"\nOUTRA = "{end("outra.conta")}"\n')

    def test_excecao_com_maximo_e_motivo_passa(self):
        self.exc = {"scripts/hook.py": {"max": 2, "motivo": "texto funcional do hook"}}
        self.config()
        self.assertEqual(self.falhas(), [])

    def test_endereco_a_mais_no_arquivo_de_excecao_reprova(self):  # contraprova: a lista tem teto
        self.exc = {"scripts/hook.py": {"max": 1, "motivo": "texto funcional do hook"}}
        self.config()
        f = self.falhas()
        self.assertEqual(len(f), 1)
        self.assertIn("no máximo 1", f[0])

    def test_excecao_sem_motivo_reprova(self):
        self.exc = {"scripts/hook.py": {"max": 2, "motivo": " "}}
        self.config()
        self.assertTrue(any("sem motivo" in f for f in self.falhas()))

    def test_excecao_obsoleta_reprova(self):  # a lista só pode encolher
        self.exc = {"scripts/hook.py": {"max": 2, "motivo": "m"}, "docs/ja_mascarado.md": {"max": 1, "motivo": "m"}}
        self.config()
        f = self.falhas()
        self.assertEqual(len(f), 1)
        self.assertIn("obsoleta", f[0])

    def test_outro_arquivo_nao_herda_a_excecao(self):
        self.exc = {"scripts/hook.py": {"max": 2, "motivo": "m"}}
        self.config()
        self.escreve("docs/z.md", end("terceira") + "\n")
        self.assertEqual(len(self.falhas()), 1)

    def test_config_ausente_ou_invalida_reprova(self):
        (self.root / eg.CONFIG).write_text("{", encoding="utf-8")
        self.assertIn("inválido", self.falhas()[0])


class CliTests(Repo):
    def cli(self, *a):
        return subprocess.run([sys.executable, str(ROOT / "scripts/email_gate.py"), "--check", "--root", str(self.root), *a], capture_output=True, text=True)

    def test_codigos_de_saida(self):
        self.assertEqual(self.cli().returncode, 0)
        self.escreve("docs/x.md", end() + "\n")
        r = self.cli()
        self.assertEqual(r.returncode, 2)
        self.assertNotIn(end(), r.stdout)

    def test_json(self):
        self.escreve("docs/x.md", end() + "\n")
        self.assertEqual(json.loads(self.cli("--json").stdout)["resultado"], "REPROVADO")


class RepositorioRealTests(unittest.TestCase):
    def test_o_repositorio_real_passa_o_gate(self):
        falhas, achados = eg.verificar(ROOT)
        self.assertEqual(falhas, [])
        self.assertTrue(achados)  # as exceções funcionais existem: o teste não passa por estar vazio

    def test_a_lista_de_excecoes_e_fechada_e_so_tem_texto_funcional(self):
        exc = json.loads((ROOT / eg.CONFIG).read_text(encoding="utf-8"))["excecoes"]
        self.assertEqual(len(exc), 12)
        for rel in exc:
            self.assertTrue(rel.startswith(("scripts/", "tests/", "config/")) or rel in (
                "docs/governanca/E49_CANAL_ENGENHARIA_ZAPIA.md", "docs/governanca/E46_RETOMADA_PROXIMA_SESSAO_20261125_26.md",
                "docs/governanca/ROTEIROS_TERMUX_N1E_20261129.md"), rel)
        for decorativo in ("CAPACIDADES_ZAPIA_VERIFICADAS", "E47_DIAGNOSTICO_FONTE_NOTEBOOK", "E48_N1_RODADA_4_PREPARO", "E52_RETOMADA_PROXIMA_SESSAO_20261128"):
            self.assertFalse(any(decorativo in rel for rel in exc), decorativo)  # decorativos foram mascarados e não podem voltar pela lista

    def test_a_decisao_esta_documentada_no_e74(self):
        doc = (ROOT / "docs/governanca/E74_MASCARAMENTO_DE_EMAILS.md").read_text(encoding="utf-8")
        for trecho in ("lista FECHADA", "config/emails_excecoes.json", "scripts/email_gate.py", "29/11/2026", "nova colagem"):
            self.assertIn(trecho, doc, trecho)


if __name__ == "__main__":
    unittest.main()
