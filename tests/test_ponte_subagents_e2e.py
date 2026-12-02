"""PTE-08: cadeia Tutor, Coach e Auditor com saídas reais de subagents (fixtures sintéticas) e contraprovas de forma. Offline."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ponte_subagents_e2e as e  # noqa: E402
import rodada_tutor_coach as rt  # noqa: E402

F = ROOT / "tests" / "fixtures" / "subagents_e2e_20261202"


def ler(n):
    return json.loads((F / n).read_text(encoding="utf-8"))


class Cadeia(unittest.TestCase):
    def test_saidas_reais_passam_na_cadeia(self):
        r = e.verificar_cadeia(ler("tutor.json"), ler("coach.json"), ler("auditor.json"))
        self.assertTrue(r["coach_viu_tutor"] and r["sintetica"])
        self.assertEqual((r["veredito"], r["achados"]), ("APROVADA_COM_RESSALVAS", 4))
        self.assertEqual(r["rodada_sha256"], e.verificar_cadeia(ler("tutor.json"), ler("coach.json"), ler("auditor.json"))["rodada_sha256"])

    def test_primeira_saida_do_tutor_foi_recusada_por_codigo(self):
        """Achado real: o pedido dizia 200 caracteres e o código aceita 120; a saída (187) foi recusada em RESUMO e refeita."""
        s = ler("tutor_1_recusada_por_codigo.json")
        self.assertGreater(len(s["resumo"]), 120)
        self.assertEqual(rt.validar_saida("tutor", s), (False, "RESUMO"))

    def test_coach_com_pedido_de_notebook_e_recusado(self):
        c = {"tipo": "pedido_api", "resumo": "Listar cadernos do Notebook.", "pedido": {"operacao": "notebook_listar", "params": {}}}
        self.assertEqual(rt.validar_saida("coach", c), (False, "OPERACAO_NAO_PERMITIDA_AO_PAPEL"))
        with self.assertRaises(ValueError):
            e.verificar_cadeia(ler("tutor.json"), c, ler("auditor.json"))

    def test_tipo_trocado_entre_papeis_e_recusado(self):
        with self.assertRaises(ValueError):
            e.verificar_cadeia(ler("coach.json"), ler("coach.json"), ler("auditor.json"))


class Auditor(unittest.TestCase):
    def ok(self, **mut):
        a = copy.deepcopy(ler("auditor.json"))
        a.update(mut)
        return e.validar_auditoria(a)

    def test_contraprovas(self):
        achado = {"criterio": 1, "gravidade": "ALTA", "resumo": "Papel violado."}
        casos = {
            "VEREDITO": self.ok(veredito="OK"),
            "APROVADA_COM_ACHADOS": self.ok(veredito="APROVADA"),
            "RESSALVAS_INCOERENTE": self.ok(achados=[achado]),
            "REPROVADA_SEM_ALTA": self.ok(veredito="REPROVADA"),
            "ACHADOS": self.ok(achados=[{**achado, "gravidade": "BAIXA"}] * 6),
            "CRITERIO": self.ok(achados=[{**achado, "criterio": 7, "gravidade": "BAIXA"}]),
            "GRAVIDADE": self.ok(achados=[{**achado, "gravidade": "GRAVE"}]),
            "RESUMO": self.ok(achados=[{**achado, "gravidade": "BAIXA", "resumo": "x" * 121}]),
            "ACHADO_FORMA": self.ok(achados=[{"criterio": 1, "gravidade": "BAIXA"}]),
        }
        for esperado, (ok, cod) in casos.items():
            with self.subTest(esperado=esperado):
                self.assertFalse(ok)
                self.assertEqual(cod, esperado)

    def test_forma_e_url(self):
        self.assertEqual(e.validar_auditoria([1]), (False, "FORMA"))
        self.assertEqual(e.validar_auditoria({**ler("auditor.json"), "extra": 1}), (False, "FORMA"))
        achado = {"criterio": 3, "gravidade": "BAIXA", "resumo": "Ver https://exemplo.com para detalhes."}
        self.assertEqual(self.ok(achados=[achado]), (False, "RESUMO"))
        self.assertEqual(self.ok(achados=[{**achado, "criterio": True, "resumo": "ok"}]), (False, "CRITERIO"))

    def test_aprovada_e_reprovada_coerentes(self):
        self.assertEqual(self.ok(veredito="APROVADA", achados=[]), (True, None))
        self.assertEqual(self.ok(veredito="REPROVADA", achados=[{"criterio": 3, "gravidade": "ALTA", "resumo": "Dado inventado."}]), (True, None))

    def test_cli(self):
        self.assertEqual(e.main(["--dir", str(F)]), 0)
        self.assertEqual(e.main(["--dir", str(F / "inexistente")]), 1)


if __name__ == "__main__":
    unittest.main()
