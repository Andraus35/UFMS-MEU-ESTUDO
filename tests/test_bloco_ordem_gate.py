"""Gate de ordem entre blocos (E118): plano real passa; cada contraprova reprova pelo motivo certo. Offline."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import bloco_ordem_gate as g  # noqa: E402

BLOCOS = json.loads((ROOT / "state/BLOCOS.json").read_text(encoding="utf-8"))
WF = json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))


def bloco(b, bid):
    return next(x for x in b["blocos"] if x["id"] == bid)


def wf(scope):
    w = copy.deepcopy(WF)
    w["active"]["scope"] = scope
    return w


def valida(b, bid, raiz, citar=True):
    x = bloco(b, bid)
    arq = Path(raiz) / x["validacao"]
    arq.parent.mkdir(parents=True, exist_ok=True)
    ids = [g._GATE_ID.match(t).group(1) for t in x["gate"] if g._GATE_ID.match(t)]
    arq.write_text("validado\n" + ("\n".join(f"{i}: PASS" for i in ids) if citar else ""), encoding="utf-8")


class PlanoReal(unittest.TestCase):
    def test_plano_real_passa_e_o_b9_vem_primeiro_em_cadeia(self):
        self.assertEqual(g.verificar(BLOCOS, WF, ROOT), [])
        self.assertEqual(BLOCOS["ordem_aprovada"][:4], ["B9A-FLUXO-ESPECIFICACAO", "B9B-FLUXO-GATES-CODIGO", "B9C-FLUXO-STUDIO-CANAL", "B9E-POLITICA-QUESTAO"])  # 05/12/2026: B9E (DEC-FLX-7) entra depois do B9C
        for ant, atual in (("B9A-FLUXO-ESPECIFICACAO", "B9B-FLUXO-GATES-CODIGO"), ("B9B-FLUXO-GATES-CODIGO", "B9C-FLUXO-STUDIO-CANAL"), ("B9C-FLUXO-STUDIO-CANAL", "B9D-FLUXO-MEDICAO-DADOS")):
            self.assertEqual(bloco(BLOCOS, atual)["classificacao"]["depende_de_blocos"], [ant])
        self.assertEqual(bloco(BLOCOS, "B9E-POLITICA-QUESTAO")["classificacao"]["depende_de_blocos"], [])  # lote próprio, por decisão dele
        o = BLOCOS["ordem_aprovada"]
        self.assertLess(o.index("B1-PONTE"), o.index("B9D-FLUXO-MEDICAO-DADOS"))  # decisão dele de 05/12/2026: a Ponte vem antes do B9D
        self.assertLess(o.index("B9D-FLUXO-MEDICAO-DADOS"), o.index("B6-HIGIENE-BOOTSTRAP"))

    def test_blocos_ja_validados_continuam_validados_pela_convencao_existente(self):
        for bid in ("B4-GOVERNANCA-PRIVACIDADE", "B3-FONTE-EDITAL"):
            self.assertTrue(g.validado(bloco(BLOCOS, bid), ROOT), bid)  # E88 e E87 citam cada gate
        self.assertTrue(g.validado(bloco(BLOCOS, "B9A-FLUXO-ESPECIFICACAO"), ROOT))  # E119 (04/12/2026) cita G9A.1 a G9A.3
        self.assertTrue(g.validado(bloco(BLOCOS, "B9B-FLUXO-GATES-CODIGO"), ROOT))  # E120 (04/12/2026) cita G9B.1 a G9B.5
        self.assertTrue(g.validado(bloco(BLOCOS, "B9C-FLUXO-STUDIO-CANAL"), ROOT))  # E121 (05/12/2026) cita G9C.1 a G9C.4; G9C.3 nao verificado por decisao dele
        self.assertFalse(g.validado(bloco(BLOCOS, "B9E-POLITICA-QUESTAO"), ROOT))

    def test_cli(self):
        self.assertEqual(g.main(["--check"]), 0)
        self.assertEqual(g.main([]), 2)
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(g.main(["--check", "--root", t]), 1)  # sem state/: falha fechada


class Contraprovas(unittest.TestCase):
    def falha(self, b, w, raiz, trecho):
        e = g.verificar(b, w, raiz)
        self.assertTrue(any(trecho in x for x in e), (trecho, e))

    def test_ativar_bloco_sem_a_dependencia_validada_reprova(self):
        with tempfile.TemporaryDirectory() as t:
            self.falha(BLOCOS, wf("Lote B9B-FLUXO-GATES-CODIGO FLX-B: x"), Path(t), "ativo no scope sem o bloco B9A-FLUXO-ESPECIFICACAO validado")
            self.falha(BLOCOS, wf("Lote B9D: pulou"), Path(t), "sem o bloco B9C-FLUXO-STUDIO-CANAL validado")

    def test_ativar_com_a_dependencia_validada_passa(self):
        with tempfile.TemporaryDirectory() as t:
            b = copy.deepcopy(BLOCOS)
            valida(b, "B9A-FLUXO-ESPECIFICACAO", t)
            self.assertEqual(g.verificar(b, wf("Lote B9B-FLUXO-GATES-CODIGO FLX-B: x"), Path(t)), [])

    def test_validacao_que_nao_cita_cada_gate_nao_vale(self):
        with tempfile.TemporaryDirectory() as t:
            b = copy.deepcopy(BLOCOS)
            valida(b, "B9A-FLUXO-ESPECIFICACAO", t, citar=False)
            self.assertFalse(g.validado(bloco(b, "B9A-FLUXO-ESPECIFICACAO"), Path(t)))
            self.falha(b, wf("Lote B9B-FLUXO-GATES-CODIGO: x"), Path(t), "sem o bloco B9A-FLUXO-ESPECIFICACAO validado")
            arq = Path(t) / bloco(b, "B9A-FLUXO-ESPECIFICACAO")["validacao"]
            arq.write_text("G9A.1 G9A.2", encoding="utf-8")  # falta o G9A.3
            self.assertFalse(g.validado(bloco(b, "B9A-FLUXO-ESPECIFICACAO"), Path(t)))

    def test_bloco_validado_fora_de_ordem_reprova(self):
        with tempfile.TemporaryDirectory() as t:
            b = copy.deepcopy(BLOCOS)
            valida(b, "B9C-FLUXO-STUDIO-CANAL", t)  # B9B e B9A não estão validados
            self.falha(b, WF, Path(t), "B9C-FLUXO-STUDIO-CANAL: validado fora de ordem, sem B9B-FLUXO-GATES-CODIGO validado")

    def test_codigo_de_bloco_inexistente_no_scope_ou_dependencia_inexistente_reprova(self):
        self.falha(BLOCOS, wf("Lote B99: x"), ROOT, "B99, que não é um bloco")
        b = copy.deepcopy(BLOCOS)
        bloco(b, "B9B-FLUXO-GATES-CODIGO")["classificacao"]["depende_de_blocos"] = ["B0-NADA"]
        self.falha(b, WF, ROOT, "depende de B0-NADA, que não existe")

    def test_scope_sem_codigo_de_bloco_nao_e_afetado(self):
        self.assertEqual(g.verificar(BLOCOS, wf("Lote CANAL-H3-C5-C6: x"), ROOT), [])
        self.assertEqual(g.verificar(BLOCOS, wf("Lote B1-PONTE-5: ponte"), ROOT), [])  # B1 não depende de bloco algum

    def test_regra_vale_para_blocos_antigos_tambem(self):
        with tempfile.TemporaryDirectory() as t:
            self.falha(BLOCOS, wf("Lote B5-QUALIDADE-ADVERSARIAL: x"), Path(t), "B5-QUALIDADE-ADVERSARIAL está ativo no scope sem o bloco B6-HIGIENE-BOOTSTRAP validado")


if __name__ == "__main__":
    unittest.main()
