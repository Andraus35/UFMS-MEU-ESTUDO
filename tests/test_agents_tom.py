"""Tom e tratamento do Tutor e do Coach (decisão do proprietário de 05/12/2026): regras presentes nos dois perfis, nome nunca gravado no repositório público,
e mensagem com saudação, nome e emoji que passa pelos gates de entrega (o tom não afrouxa regra)."""
import copy
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import delivery_gate as g  # noqa: E402
import gates_mot  # noqa: E402

TRECHOS = ("Saudação com o nome, sempre", "Humano e amigável, com emoji", "Sincero e firme ao corrigir", "Motivador ao incentivar", "O tom não afrouxa regra alguma",
           "nunca é gravado no repositório público nem inventado", "A honestidade vale mais que a simpatia")
SHA = "f" * 40
RECIBO = {"sha": SHA, "hashes": {"AGENTS.md": "a" * 64, "ROADMAP.md": "b" * 64}}
AGORA = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)


def vai(corpo, papel):
    env = {"tipo": "ORIENTACAO", "papel": papel, "sha_contrato": SHA, "recibo": copy.deepcopy(RECIBO), "corpo": corpo, "alegacoes": []}
    return g.verificar_entrega(env, {"sha_contrato": SHA, "edital": g.carregar_edital(), "recibo_esperado": RECIBO}, "bloqueio", AGORA)


class RegrasDeTomTests(unittest.TestCase):
    def test_os_dois_perfis_trazem_as_regras_dentro_de_regras(self):
        for nome in ("TUTOR", "COACH"):
            s = (ROOT / "agents" / f"{nome}.md").read_text(encoding="utf-8")
            regras = s[s.index("## Regras"):s.index("## Limites e segurança")]
            for t in TRECHOS:
                self.assertIn(t, regras, f"{nome}: {t}")

    def test_cada_perfil_diz_o_que_e_seu(self):
        self.assertIn("continuam do Coach", (ROOT / "agents/TUTOR.md").read_text(encoding="utf-8"))
        self.assertIn("mensagens curtas e uma ação principal", (ROOT / "agents/COACH.md").read_text(encoding="utf-8"))

    def test_o_nome_do_estudante_nao_esta_nos_perfis_do_repositorio_publico(self):
        for nome in ("TUTOR", "COACH", "ZAPIA"):
            s = (ROOT / "agents" / f"{nome}.md").read_text(encoding="utf-8").lower()
            for proibido in ("andraus", "souza", "merchan", "@gmail"):
                self.assertNotIn(proibido, s, f"{nome}: {proibido}")


class MensagemComTomPassaPelosGatesTests(unittest.TestCase):
    def test_saudacao_nome_e_emoji_sao_aceitos(self):
        for papel, corpo in (("tutor", "Oi, Maria! 😊 Hoje vamos revisar Português com calma: boa base, bora manter o ritmo! 💪"),
                             ("coach", "Bom dia, Maria! 🌞 Ainda não vi a sessão de ontem. Vamos retomar hoje com um caderno curto? 📚"),
                             ("coach", "Olá, Maria! 👏 Parabéns pela constância: um passo de cada vez. 🚀")):
            r = vai(corpo, papel)
            self.assertEqual(r["decisao"], "ACEITA", (corpo, r["motivos"], r["avisos"]))
            self.assertEqual(gates_mot.verificar_mensagem(corpo)["falhas"], [])

    def test_correcao_firme_e_sincera_passa_mas_fato_inventado_continua_recusado(self):
        self.assertEqual(vai("Oi, Maria! 🙂 Preciso ser sincero: esse tópico ainda está fraco e merece uma revisão firme hoje.", "tutor")["decisao"], "ACEITA")
        r = vai("Oi, Maria! 😊 Você teve 12 acertos e há 40 questões disponíveis nesse filtro.", "tutor")  # simpatia não libera dado inventado
        self.assertEqual(r["decisao"], "RECUSADA")
        self.assertIn("disponibilidade_de_questoes_afirmada", r["motivos"])
        self.assertEqual(vai("Oi, Maria! 😊 Veja https://exemplo.org/x", "coach")["decisao"], "RECUSADA")  # link fora da lista continua recusado


if __name__ == "__main__":
    unittest.main()
