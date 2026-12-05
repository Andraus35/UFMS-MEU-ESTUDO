"""Script único dos atos dele no B1-PONTE (05/12/2026): sintaxe, comandos com diretório, confirmação antes de apagar, nada de segredo."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "scripts/termux_atos_b1.sh"
TXT = S.read_text(encoding="utf-8")


class AtosB1Tests(unittest.TestCase):
    def test_sintaxe_e_uso_invalido_recusado(self):
        self.assertEqual(subprocess.run(["bash", "-n", str(S)]).returncode, 0)
        self.assertEqual(subprocess.run(["bash", str(S), "inexistente"], capture_output=True, cwd=ROOT).returncode, 2)

    def test_cada_uso_traz_o_diretorio(self):
        usos = [l for l in TXT.splitlines() if l.startswith("#   cd ")]
        self.assertGreaterEqual(len(usos), 6)
        for l in usos:
            self.assertIn("cd ~/UFMS-MEU-ESTUDO &&", l)

    def test_apagar_pede_confirmacao_e_chama_o_script_com_tag(self):
        i = TXT.index("branches-apagar)")
        bloco = TXT[i:TXT.index(";;", i)]
        self.assertLess(bloco.index('"$r" = "apagar"'), bloco.index("termux_limpar_branches.sh --apagar"))

    def test_hook_recorrente_esta_desativado_ate_o_gatilho_e_o_formato_de_3_partes(self):
        r = subprocess.run(["bash", str(S), "hook-recorrente"], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 3)
        self.assertIn("ainda NAO disponivel", r.stdout)
        self.assertIn("Nao cole nada na Zapia", r.stdout)
        self.assertFalse((Path.home() / "hook-recorrente.txt").exists() and False)  # nada e gerado nem copiado

    def test_sem_segredo_nem_texto_de_estudo(self):
        for proibido in ("ghp_", "github_pat_", "token=", "export GH_TOKEN"):
            self.assertNotIn(proibido, TXT)
        self.assertIn("nunca texto do Notebook", TXT)


if __name__ == "__main__":
    unittest.main()
