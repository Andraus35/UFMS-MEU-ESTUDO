"""B9E (D-33, S10-R14): a regra da questão literal de prova de banca está no perfil do Tutor com os vetos e a ressalva de que o código ainda recusa;
o texto de questão continua recusado pelo gate de entrega (a regra não afrouxa nada)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import agent_commands  # noqa: E402

TUTOR = (ROOT / "agents" / "TUTOR.md").read_text(encoding="utf-8")
REGRA15 = TUTOR.split("\n15. ", 1)[1].split("\n\n## ", 1)[0]


class QuestaoLiteralTutorTests(unittest.TestCase):
    def test_regra_15_tem_a_excecao_os_vetos_e_a_ressalva(self):
        for trecho in ("prova de banca identificada", "banca, ano e cargo", "Notebook privado", "campos fechados da S10-R14",
                       "comentário do professor", "mapas", "comentários de alunos", "vídeos do TEC", "nunca",
                       "repositório público", "ainda recusam texto literal de questão", "não tentar contorná-los"):
            self.assertIn(trecho, REGRA15, trecho)

    def test_regras_antigas_apontam_a_excecao_sem_apagar_o_veto(self):
        self.assertIn("nunca copiados literalmente da plataforma (salvo a exceção da regra 15)", TUTOR)
        self.assertIn("a questão de prova de banca da regra 15", TUTOR)
        self.assertIn("nenhum texto de questão", TUTOR)  # regra 14: o tom e as mensagens seguem sem texto de questão
        self.assertIn("Não incluir comentário de professor, recursos do TEC", TUTOR)

    def test_codigo_ainda_veta_enunciado_literal(self):
        self.assertTrue(agent_commands.texto_de_questao("Enunciado: Assinale a alternativa correta sobre o ato administrativo. (A) discricionário (B) vinculado (C) nulo (D) anulável"))

    def test_regra_15_nao_vai_para_coach_nem_zapia_ainda(self):
        for perfil in ("COACH", "ZAPIA"):
            self.assertNotIn("Questão literal de prova de banca", (ROOT / "agents" / f"{perfil}.md").read_text(encoding="utf-8"), perfil)


if __name__ == "__main__":
    unittest.main()
