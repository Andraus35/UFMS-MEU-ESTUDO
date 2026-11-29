"""E64 (PP-03): contraprova sem citação. Estado esperado: RESPONDIDO, "nao consta nas fontes" e citacao_trecho vazio. Parada SEM_CITACAO nela é parada falsa. Offline."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import agendar_rotina as ar  # noqa: E402
import notebook_response_check as nrc  # noqa: E402
import volta_n1 as vn  # noqa: E402
import test_volta_n1 as tv  # noqa: E402
import test_termux_prova_n1 as tp  # noqa: E402
import test_e63_hook_v7 as t63  # noqa: E402

FRASE = "No citation is not an error: keep RESPONDIDO."
ESP = {"nome": "n1-contraprova.json", "hash_corpo": tv.META["itens"]["n1-contraprova.json"]["hash_corpo"], "fonte_nome": tv.META["fonte_nome"]}


def parada(codigo="SEM_CITACAO", **mud):
    return tv.resp("n1-contraprova.json", estado="PARADO", texto_literal="", citacao_trecho="", codigo_parada=codigo, **mud)


class HookTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import renderiza_hook_n1 as rh
        cls.texto = rh.renderizar(t63.META)

    def test_sem_citacao_continua_respondido_e_o_codigo_nao_existe_no_hook(self):
        self.assertIn(FRASE, self.texto)
        self.assertIn("if none, citacao_trecho stays empty.", self.texto)
        self.assertNotIn("SEM_CITACAO", self.texto)

    def test_cabe_na_folga(self):
        self.assertLessEqual(len(self.texto), 3950)

    def test_check_do_repositorio_limpo(self):
        self.assertEqual(ar.check(), [])

    def test_mutacoes_recusadas(self):
        for troca in (lambda t: t.replace(" " + FRASE, ""), lambda t: t.replace("keep RESPONDIDO", "stop with PARADO"), lambda t: t.replace("citacao_trecho stays empty.", "citacao_trecho must be filled."),
                      lambda t: t + " Use SEM_CITACAO when there is no citation."):
            with t63.modelo_com(troca) as d:
                self.assertTrue(ar.check(Path(d)))


class ConferidorTest(unittest.TestCase):
    def test_estado_esperado_da_contraprova_confere(self):
        ok = tv.resp("n1-contraprova.json", texto_literal="Isso não consta nas fontes.", citacao_trecho="")
        self.assertIsNone(nrc.conferir(ok, ESP, tv.FONTE, contraprova=True))

    def test_contraprova_com_citacao_ou_sem_abstencao_falha(self):
        com = tv.resp("n1-contraprova.json", texto_literal="Isso não consta nas fontes.", citacao_trecho="obedecerá")
        self.assertEqual(nrc.conferir(com, ESP, tv.FONTE, contraprova=True), "CONTRAPROVA_FALHOU")
        sem = tv.resp("n1-contraprova.json", texto_literal="Prescreve em cinco anos.", citacao_trecho="")
        self.assertEqual(nrc.conferir(sem, ESP, tv.FONTE, contraprova=True), "CONTRAPROVA_FALHOU")

    def test_parada_sem_citacao_na_contraprova_e_reconhecida(self):
        self.assertTrue(nrc.parada_sem_citacao_na_contraprova(parada(), True))

    def test_so_a_parada_exata_na_contraprova_conta(self):
        self.assertFalse(nrc.parada_sem_citacao_na_contraprova(parada(), False))  # na fonte a citação é esperada
        self.assertFalse(nrc.parada_sem_citacao_na_contraprova(parada("LOGIN"), True))
        self.assertFalse(nrc.parada_sem_citacao_na_contraprova(parada("SEM_CITACAO_ABERTA"), True))
        self.assertFalse(nrc.parada_sem_citacao_na_contraprova(tv.resp("n1-contraprova.json", texto_literal="Isso não consta nas fontes.", citacao_trecho=""), True))
        for lixo in (b"", b"nao e json", b"[]", b'"SEM_CITACAO"', None, 5):
            self.assertFalse(nrc.parada_sem_citacao_na_contraprova(lixo, True))


class VoltaN1Test(unittest.TestCase):
    def linha(self, bruto):
        b = tv.boas()
        b["n1-contraprova.json"] = bruto
        r = vn.processar(tv.META, tv.FONTE, b)
        return r, next(i for i in r["relatorio_tutor"] if i["comando"] == "n1-contraprova.json")

    def test_rotulo_proprio_e_veredito_continua_nao_provado(self):
        r, linha = self.linha(parada())
        self.assertEqual(linha["conferencia"], "PARADA_SEM_CITACAO_NA_CONTRAPROVA")
        self.assertEqual((linha["estado"], r["veredito"], r["parados"]), ("PARADO", vn.NAO_PROVADO, 1))

    def test_outras_paradas_seguem_registradas(self):
        _, linha = self.linha(parada("LOGIN"))
        self.assertEqual(linha["conferencia"], "PARADA_REGISTRADA")

    def test_fonte_parada_por_sem_citacao_nao_ganha_o_rotulo(self):
        b = tv.boas()
        b["n1-fonte.json"] = tv.resp("n1-fonte.json", estado="PARADO", texto_literal="", citacao_trecho="", codigo_parada="SEM_CITACAO")
        r = vn.processar(tv.META, tv.FONTE, b)
        self.assertEqual(next(i for i in r["relatorio_tutor"] if i["comando"] == "n1-fonte.json")["conferencia"], "PARADA_REGISTRADA")


class ProvaN1ShTest(tp.N1Base):
    def setUp(self):
        super().setUp()
        self.assertEqual(self.roda("preparar").returncode, 0)

    def test_conferir_rotula_a_contraprova_parada_por_falta_de_citacao(self):
        self.responde("n1-contraprova.json", estado="PARADO", texto_literal="", citacao_trecho="", codigo_parada="SEM_CITACAO")
        r = self.roda("conferir")
        self.assertEqual(r.returncode, 2)
        self.assertIn("PARADA_SEM_CITACAO_NA_CONTRAPROVA", r.stdout)
        self.assertNotIn("PARADA_REGISTRADA", r.stdout.split("n1-contraprova.json", 1)[1].split("\n", 1)[0])

    def test_a_fonte_parada_por_sem_citacao_continua_parada_registrada(self):
        self.responde("n1-fonte.json", estado="PARADO", texto_literal="", citacao_trecho="", codigo_parada="SEM_CITACAO")
        self.assertIn("PARADA_REGISTRADA", self.roda("conferir").stdout)


if __name__ == "__main__":
    unittest.main()
