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
        self.assertGreaterEqual(len(usos), 9)
        for l in usos:
            self.assertIn("cd ~/UFMS-MEU-ESTUDO &&", l)

    def test_apagar_pede_confirmacao_e_chama_o_script_com_tag(self):
        i = TXT.index("branches-apagar)")
        bloco = TXT[i:TXT.index(";;", i)]
        self.assertLess(bloco.index('"$r" = "apagar"'), bloco.index("termux_limpar_branches.sh --apagar"))

    def test_hook_recorrente_usa_as_3_partes_no_formato_permitido_e_nao_ativa_nada(self):
        i = TXT.index("  hook-recorrente)")
        bloco = TXT[i:TXT.index("    ;;\n", i)]
        self.assertIn("--mensagens-criar", bloco)
        self.assertIn("for i in 1 2 3", bloco)
        self.assertIn("NAO cria ordem nem ativa rodada", bloco)
        self.assertIn("NAO traga a resposta dela", bloco)
        self.assertNotIn("gh api", bloco)
        self.assertNotIn("exit 3", bloco)

    def test_hook_via_criar_usa_as_3_partes_e_nao_atualiza_outros_hooks(self):
        i = TXT.index("  hook-via-criar)")
        bloco = TXT[i:TXT.index("    ;;\n", i)]
        self.assertIn("canal_hook.py --mensagens-criar", bloco)
        self.assertIn("for i in 1 2 3", bloco)
        self.assertIn("NAO atualiza nenhum outro hook", bloco)
        self.assertIn("NAO traga a resposta dela", bloco)
        self.assertNotIn("gh api", bloco)

    def test_rotulagem_grava_so_localmente_e_o_resumo_nao_leva_texto(self):
        i = TXT.index("  rotular)")
        bloco = TXT[i:TXT.index("  status)", i)]
        self.assertIn('--saida "$n1/rotulos.json"', bloco)
        self.assertIn("nunca texto do Notebook", bloco)
        self.assertNotIn("git push", bloco)
        self.assertNotIn("gh api", bloco)

    def test_sem_segredo_nem_texto_de_estudo(self):
        for proibido in ("ghp_", "github_pat_", "token=", "export GH_TOKEN"):
            self.assertNotIn(proibido, TXT)
        self.assertIn("nunca texto do Notebook", TXT)


if __name__ == "__main__":
    unittest.main()
