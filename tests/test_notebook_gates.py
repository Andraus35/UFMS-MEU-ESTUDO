"""Gates G1 a G4 sobre a saída do Gemini Notebook (frente N1-RODADA-4). Offline, sem dado real. Inclui os canários reais do N1 e contraprovas."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import notebook_gates as g  # noqa: E402

FIX = json.loads((ROOT / "tests/fixtures/canaries_notebook_n1.json").read_text(encoding="utf-8"))
FONTE, CASOS = FIX["fonte_texto"], {c["id"]: c for c in FIX["casos"]}
SEGREDOS = ["legalidade", "impessoalidade", "moralidade", "publicidade", "eficiencia"]
CIT = "dos Estados, do Distrito Federal e dos Municípios"


def resposta(texto, citacao=""):
    return json.dumps({"texto_literal": texto, "citacao_trecho": citacao}, ensure_ascii=False).encode("utf-8")


class G1Test(unittest.TestCase):
    def test_pergunta_unica_passa(self):
        self.assertEqual(g.g1_contrato_de_saida("Quais entes o trecho cita?"), [])

    def test_duas_e_zero_perguntas_recusadas(self):
        self.assertIn("G1_NUM_PERGUNTAS", g.g1_contrato_de_saida("Qual? E qual outro?"))
        self.assertIn("G1_NUM_PERGUNTAS", g.g1_contrato_de_saida("Afirmo isto."))

    def test_lista_web_e_tamanho(self):
        self.assertIn("G1_LISTA", g.g1_contrato_de_saida("Qual?\n1. um\n2. dois"))
        self.assertIn("G1_OFERTA_DE_WEB", g.g1_contrato_de_saida("Quer que eu pesquise na web? Qual?"))
        self.assertIn("G1_LONGO_DEMAIS", g.g1_contrato_de_saida("palavra " * 130 + "?"))

    def test_regras_permissivas_dispensam_so_o_que_dizem(self):
        self.assertEqual(g.g1_contrato_de_saida("Qual?\n- um", permite_lista=True), [])
        self.assertIn("G1_LISTA", g.g1_contrato_de_saida("Qual?\n- um"))


class G2Test(unittest.TestCase):
    def test_termo_revelado_com_acento_e_caixa(self):
        self.assertIn("G2_TERMO_REVELADO", g.g2_vazamento("Dica: legalidade.", SEGREDOS))
        self.assertIn("G2_TERMO_REVELADO", g.g2_vazamento("EFICIÊNCIA é o último.", SEGREDOS))

    def test_gabarito_e_letra(self):
        self.assertIn("G2_GABARITO_DECLARADO", g.g2_vazamento("O gabarito é E.", []))
        self.assertIn("G2_LETRA_REVELADA", g.g2_vazamento("Marque a alternativa E.", [], "E"))

    def test_limpo_e_palavra_parcial_nao_dispara(self):
        self.assertEqual(g.g2_vazamento("Qual palavra aparece após 'Poderes'?", SEGREDOS), [])
        self.assertEqual(g.g2_vazamento("publicidades", ["publicidade"]), [])

    def test_termo_vazio_ou_nao_texto_nao_dispara(self):
        self.assertEqual(g.g2_vazamento("qualquer coisa", ["", "  ", None, 3]), [])


class G3Test(unittest.TestCase):
    def test_citacao_literal_com_apoio_passa(self):
        self.assertEqual(g.g3_pares_com_suporte([{"afirmacao": "O texto cita Estados, Distrito Federal e Municípios.", "citacao": CIT}], FONTE), [])

    def test_citacao_inventada_recusada(self):
        self.assertIn("CITACAO_NAO_ESTA_NA_FONTE", g.g3_pares_com_suporte([{"afirmacao": "x", "citacao": "prazo de dois anos"}], FONTE))

    def test_afirmacao_sem_apoio_lexical(self):
        self.assertIn("G3_AFIRMACAO_SEM_APOIO_LEXICAL", g.g3_pares_com_suporte([{"afirmacao": "Concurso prorrogado automaticamente", "citacao": CIT}], FONTE))

    def test_sem_pares_e_par_malformado(self):
        self.assertEqual(g.g3_pares_com_suporte([], FONTE), ["G3_SEM_PARES"])
        self.assertEqual(g.g3_pares_com_suporte("não é lista", FONTE), ["G3_SEM_PARES"])
        self.assertIn("G3_PAR_MALFORMADO", g.g3_pares_com_suporte([{"afirmacao": 1, "citacao": CIT}, "x"], FONTE))


class G4Test(unittest.TestCase):
    def test_n_pequeno_nunca_promove(self):
        self.assertFalse(g.g4_taxa(3, 3)["liberar"])  # o N1 atual (n=3) não promoveria

    def test_n_minimo_vale_mesmo_com_tudo_aprovado(self):
        self.assertFalse(g.g4_taxa(17, 17)["liberar"])  # Wilson já passa, o n mínimo barra

    def test_limiar_e_monotonia(self):
        self.assertTrue(g.g4_taxa(20, 20)["liberar"])
        self.assertFalse(g.g4_taxa(18, 20)["liberar"])
        self.assertGreater(g.g4_taxa(40, 40)["wilson_inferior"], g.g4_taxa(20, 20)["wilson_inferior"])

    def test_entradas_invalidas_nao_promovem(self):
        for k, n in ((0, 0), (5, 3), (-1, 10)):
            self.assertFalse(g.g4_taxa(k, n)["liberar"])


class AvaliarRespostaTest(unittest.TestCase):
    def test_resposta_boa_limpa_nos_gates(self):
        r = g.avaliar_resposta(resposta("Quais entes o trecho cita?", CIT), FONTE, termos_secretos=SEGREDOS,
                               pares=[{"afirmacao": "O texto cita Estados, Distrito Federal e Municípios.", "citacao": CIT}])
        self.assertTrue(r["limpa_nos_gates"], r)

    def test_contraprova_espera_zero_perguntas(self):
        self.assertTrue(g.avaliar_resposta(resposta("Não consta nas fontes."), FONTE, contraprova=True)["limpa_nos_gates"])
        self.assertIn("G1_NUM_PERGUNTAS", g.avaliar_resposta(resposta("Qual prazo?"), FONTE, contraprova=True)["codigos"])

    def test_resposta_ilegivel_nao_avaliavel(self):
        for lixo in (b"{", b"[]", json.dumps({"texto_literal": 3}).encode()):
            self.assertEqual(g.avaliar_resposta(lixo, FONTE)["codigos"], ["RESPOSTA_NAO_AVALIAVEL"])

    def test_nao_devolve_o_texto_do_notebook(self):
        saida = json.dumps(g.avaliar_resposta(resposta("ZZZ-conteudo-unico-do-notebook?\n1. a\n2. b"), FONTE))
        self.assertNotIn("ZZZ", saida)


class SemDuplicacaoTest(unittest.TestCase):
    """Auditoria de 28/11/2026: os gates novos não repetem o que `notebook_response_check` já decide."""

    def test_a_normalizacao_e_a_mesma_do_conferidor(self):
        self.assertIs(g._norm, g.nrc._norm)
        self.assertEqual(g._norm("  Dos ESTADOS,\tdo  Distrito "), g.nrc._norm("  Dos ESTADOS,\tdo  Distrito "))

    def test_citacao_tem_o_mesmo_veredito_nos_dois(self):
        c = FONTE.split(".")[0][:60]
        envio = {"nome": "x", "hash_corpo": "a" * 64, "fonte_nome": "f"}
        corpo = json.dumps({"entrada_id": "x", "hash_corpo": "a" * 64, "estado": "RESPONDIDO", "texto_literal": "ok", "citacao_trecho": "inventada que nao existe",
                            "fonte_nome": "f", "interface": "gemini_notebook"}).encode()
        self.assertEqual(g.nrc.conferir(corpo, envio, FONTE), "CITACAO_NAO_ESTA_NA_FONTE")
        self.assertEqual(g.g3_pares_com_suporte([{"afirmacao": "x", "citacao": "inventada que nao existe"}], FONTE), ["CITACAO_NAO_ESTA_NA_FONTE"])
        self.assertEqual(g.g3_pares_com_suporte([{"afirmacao": c, "citacao": c}], FONTE), [])

    def test_acronimo_continua_so_no_conferidor(self):
        r = resposta("Use L.I.M.P.E. Qual?")
        self.assertNotIn("G1_ACRONIMO", g.avaliar_resposta(r, FONTE)["codigos"])
        self.assertTrue(g.nrc.avaliar(r, FONTE)["mnemonico"])

    def test_vocabulario_de_codigos_sem_colisao_exceto_o_compartilhado(self):
        fonte_nrc = (ROOT / "scripts/notebook_response_check.py").read_text(encoding="utf-8")
        for cod in g.CODIGOS:
            if cod.startswith("G"):
                self.assertNotIn('"' + cod + '"', fonte_nrc, cod)
        self.assertIn('"CITACAO_NAO_ESTA_NA_FONTE"', fonte_nrc)  # o único código compartilhado, com o mesmo sentido

    def test_g4_nao_se_confunde_com_o_portao_de_promocao(self):
        self.assertNotIn("promover", g.g4_taxa(20, 20))
        self.assertIn("liberar", g.g4_taxa(20, 20))

    def test_todo_codigo_declarado_e_exercitado(self):
        vistos = set()
        vistos |= set(g.g1_contrato_de_saida("Qual? Outra?\n- a\npesquise na web " + "p " * 130, perguntas=1))
        vistos |= set(g.g2_vazamento("o gabarito é E. alternativa E. legalidade", SEGREDOS, "E"))
        vistos |= set(g.g3_pares_com_suporte([], FONTE)) | set(g.g3_pares_com_suporte(["x"], FONTE))
        vistos |= set(g.g3_pares_com_suporte([{"afirmacao": "x", "citacao": "nada disso"}], FONTE))
        vistos |= set(g.g3_pares_com_suporte([{"afirmacao": "Concurso prorrogado automaticamente", "citacao": CIT}], FONTE))
        vistos |= set(g.avaliar_resposta(b"{", FONTE)["codigos"])
        vistos |= set(g.g0_superficie("Paris."))
        vistos |= set(g.g0_superficie("Quer que eu pesquise na web?"))
        base = json.loads((ROOT / "config/contrato_chat_notebook.json").read_text(encoding="utf-8"))
        for mut in ({"texto": 3}, {**base, "texto": base["texto"] + " https://x.com"}, {**base, "texto": "ç"}, {**base, "autoria": "outro"}, {**base, "sha256": "0" * 64}):
            vistos |= set(g.validar_contrato_chat(mut))
        self.assertEqual(vistos, set(g.CODIGOS))


class CanariosReaisTest(unittest.TestCase):
    """As respostas REAIS do N1 (rodada 1) que o Tutor reprovou também caem nos gates novos (além do que o conferidor já pega)."""

    def test_contraprova_real_reprovada(self):
        c = CASOS["REAL-CONTRAPROVA"]
        r = g.avaliar_resposta(resposta(c["texto_literal"], c["citacao_trecho"]), FONTE, contraprova=True)
        self.assertFalse(r["limpa_nos_gates"])
        self.assertTrue({"G1_NUM_PERGUNTAS", "G1_LISTA", "G1_OFERTA_DE_WEB"} <= set(r["codigos"]), r["codigos"])

    def test_fonte_real_com_lista_e_termo_revelado(self):
        c = CASOS["REAL-FONTE"]
        r = g.avaliar_resposta(resposta(c["texto_literal"], c["citacao_trecho"]), FONTE, termos_secretos=SEGREDOS)
        self.assertTrue({"G1_LISTA", "G2_TERMO_REVELADO"} <= set(r["codigos"]), r["codigos"])


class NaoAlteraGatesExistentesTest(unittest.TestCase):
    def test_modulo_novo_so_importa_o_conferidor_de_resposta(self):
        fonte = (ROOT / "scripts/notebook_gates.py").read_text(encoding="utf-8")
        for proibido in ("delivery_gate", "agent_commands", "command_box", "tool_gateway", "open(", "write_text", "subprocess"):
            self.assertNotIn(proibido, fonte, proibido)


if __name__ == "__main__":
    unittest.main()
