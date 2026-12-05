"""Script do Termux para os atos dele (E126): as 3 mensagens geradas são IDÊNTICAS às do código, sem colar, sem enviar, sem gravar no repositório. Offline."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import canal_n1x as c  # noqa: E402

SH = ROOT / "scripts" / "termux_atos_dele.sh"


def roda(*args):
    return subprocess.run(["bash", str(SH), *args], cwd=ROOT, capture_output=True, text=True, timeout=60)


class TermuxAtosTest(unittest.TestCase):
    def test_sintaxe_e_uso(self):
        self.assertEqual(subprocess.run(["bash", "-n", str(SH)]).returncode, 0)
        r = roda("xyz")
        self.assertEqual(r.returncode, 2)
        self.assertIn("uso:", r.stderr)
        self.assertEqual(roda("hook", "--opcao-estranha").returncode, 2)

    def test_hook_gera_as_tres_mensagens_identicas_as_do_codigo(self):
        with tempfile.TemporaryDirectory() as t:
            r = roda("hook", "--sem-pull", "--sem-espera", "--sem-clipboard", "--saida", t)
            self.assertEqual(r.returncode, 0, r.stderr)
            esperado = c.mensagens_atualizar("6894e510")
            for i in (1, 2, 3):
                self.assertEqual((Path(t) / f"m{i}.txt").read_text(encoding="utf-8"), esperado[i - 1], i)
            self.assertIn("me diga só 'colado'", r.stdout)
            self.assertNotIn("token", r.stdout.lower())

    def test_o_script_nao_cola_nem_envia_nem_grava_no_repositorio(self):
        fonte = SH.read_text(encoding="utf-8")
        for proibido in ("git push", "git commit", "curl ", "gh api -X", "--method", "api.github.com"):
            self.assertNotIn(proibido, fonte)
        antes = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout
        with tempfile.TemporaryDirectory() as t:
            roda("hook", "--sem-pull", "--sem-espera", "--sem-clipboard", "--saida", t)
        depois = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout
        self.assertEqual(antes, depois)

    def test_dados_so_le_e_aponta_o_passo_de_acesso(self):
        fonte = SH.read_text(encoding="utf-8")
        self.assertIn("https://github.com/apps/claude/installations/select_target", fonte)
        self.assertIn("NÃO cole token no chat", fonte)
        self.assertNotIn("PUT", fonte)


if __name__ == "__main__":
    unittest.main()
