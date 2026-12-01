"""E99: a pesquisa de apoio ao PEND-01 cita fontes, declara o que não leu e não promete imunidade."""
import re
import unittest
from pathlib import Path

DOC = (Path(__file__).resolve().parents[1] / "docs/governanca/E99_PESQUISA_CONEXAO_ENTRE_AGENTES_MELHORES_PRATICAS.md").read_text(encoding="utf-8")


class E99Tests(unittest.TestCase):
    def test_cita_fontes_primarias_e_declara_o_que_nao_leu(self):
        self.assertGreaterEqual(len(set(re.findall(r"https://[^\s)]+", DOC))), 10)
        for t in ("Não li", "não foram abertos", "Confiança: B", "não foi verificada"):
            self.assertIn(t, DOC, t)

    def test_nao_promete_imunidade_e_registra_a_decisao_dele(self):
        self.assertIn("não* \"o Tutor é imune\"".replace("*", ""), DOC.replace("**não**", "não"))
        for t in ("todas as quatro práticas", "corretor de credencial", "não cobre", "sem meta numérica"):
            self.assertIn(t, DOC, t)

    def test_nao_cria_a_entrega_do_pend_01(self):
        self.assertFalse((Path(__file__).resolve().parents[1] / "docs/governanca/E91_PONTO_DE_ENTRADA_DOS_GATES.md").exists())


if __name__ == "__main__":
    unittest.main()
