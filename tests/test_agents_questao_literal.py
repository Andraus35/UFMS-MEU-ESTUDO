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
                       "repositório público", "não distingue literal de reformulado", "sem gate de código", "segue recusando texto de questão em mensagem e envelope"):
            self.assertIn(trecho, REGRA15, trecho)

    def test_regras_antigas_apontam_a_excecao_sem_apagar_o_veto(self):
        self.assertIn("nunca copiados literalmente da plataforma (salvo a exceção da regra 15)", TUTOR)
        self.assertIn("a questão de prova de banca da regra 15", TUTOR)
        self.assertIn("nenhum texto de questão", TUTOR)  # regra 14: o tom e as mensagens seguem sem texto de questão
        self.assertIn("Não incluir comentário de professor, recursos do TEC", TUTOR)

    def test_codigo_ainda_veta_enunciado_literal(self):
        self.assertTrue(agent_commands.texto_de_questao("Enunciado: Assinale a alternativa correta sobre o ato administrativo. (A) discricionário (B) vinculado (C) nulo (D) anulável"))

    def test_coach_zapia_e_guardrails_mantem_a_excecao_estreita(self):
        coach = (ROOT / "agents" / "COACH.md").read_text(encoding="utf-8").split("\n13. ", 1)[1].split("\n\n## ", 1)[0]
        zapia = (ROOT / "agents" / "ZAPIA.md").read_text(encoding="utf-8").split("\n10. ", 1)[1].split("\n\n## ", 1)[0]
        fontes = (ROOT / "guardrails" / "SOURCES.md").read_text(encoding="utf-8")
        for trecho in ("só** para o Tutor", "nunca", "comentário do professor", "identificador, assunto e resultado agregado", "segue recusando"):
            self.assertIn(trecho, coach, trecho)
        for trecho in ("transporta", "dentro** de `enviar_prompt_notebook`", "fila do `entrada`", "nunca** leva comentário do professor", "Se o validador recusar o comando"):
            self.assertIn(trecho, zapia, trecho)
        self.assertIn("Exceção única (D-33", fontes)
        self.assertIn("nunca ao repositório público", fontes)
    def test_estado_medido_do_validador_do_prompt(self):
        import notebook_prompt_validator as v
        base = {"topico": "Direito Administrativo", "lacuna": "Poderes administrativos", "metodo": "Fazer perguntas de recuperação com dicas graduais",
                "exigencia_fonte": "Citar o trecho e dizer não consta nas fontes", "formato_saida": "Lista curta"}
        c1 = dict(base, enunciado_reformulado="Segundo a Lei 8.112/1990, o servidor estável só perderá o cargo por sentença transitada em julgado ou processo disciplinar. Assinale a correta.",
                  alternativas=["A demissão independe de ampla defesa.", "A demissão exige processo com ampla defesa.", "A demissão é livre."], gabarito="B")
        self.assertTrue(v.validar(c1).ok)  # campos C1: não distingue literal de reformulado; banca, ano e cargo não são conferidos
        self.assertEqual(v.validar(dict(base, enunciado="Qual a capital?")).codigo, "CAMPO_PROIBIDO")
        self.assertEqual(v.validar(dict(base, lacuna="Considere a questão: assinale a correta (A) x (B) y (C) z")).codigo, "QUESTAO_INTEGRAL")
        self.assertFalse(v.validar(dict(c1, alternativas=["Veja o comentário do professor sobre isso.", "B certa.", "C errada."])).ok)


if __name__ == "__main__":
    unittest.main()
