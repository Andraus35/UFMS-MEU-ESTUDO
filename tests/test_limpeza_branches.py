"""E107 (05/12/2026): a lista de branches a apagar nunca inclui a main, a branch de trabalho, as archive/ nem a do PR #94 (trabalho nunca mesclado); o script cria a tag antes de apagar e é simulação por padrão."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LISTA = [l.strip() for l in (ROOT / "docs/governanca/E107_LISTA_BRANCHES_A_APAGAR.txt").read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
SCRIPT = (ROOT / "scripts/termux_limpar_branches.sh").read_text(encoding="utf-8")


class LimpezaDeBranchesTests(unittest.TestCase):
    def test_lista_nao_inclui_o_que_deve_ficar(self):
        self.assertEqual(len(LISTA), len(set(LISTA)))
        for proibida in ("main", "ccr-d4d7c432-uuwyac", "ccr-9699853e-b5gizp", "claude/ufms-meu-estudo-rm09-o778z5"):
            self.assertNotIn(proibida, LISTA)
        self.assertFalse([n for n in LISTA if n.startswith("archive/")])
        self.assertIn("ccr-eb485ab2-i6bdf9", LISTA)

    def test_script_cria_a_tag_antes_de_apagar_e_e_simulacao_por_padrao(self):
        self.assertLess(SCRIPT.index("git/refs\" -f \"ref=refs/tags/arquivo/branches/"), SCRIPT.index("-X DELETE"))
        self.assertIn('if [ "$MODO" != "--apagar" ]', SCRIPT)
        self.assertIn("FALHOU tag (branch mantida)", SCRIPT)
        self.assertIn("cd /home/user/UFMS-MEU-ESTUDO &&", SCRIPT)  # regra dele: comando com o diretório

    def test_sintaxe_do_script(self):
        self.assertEqual(subprocess.run(["bash", "-n", str(ROOT / "scripts/termux_limpar_branches.sh")]).returncode, 0)


if __name__ == "__main__":
    unittest.main()
