"""Ligação das necessidades e dos achados da auditoria (E118) ao plano e à leitura dos agentes: cobertura determinística e rotas de sessão."""
import copy
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import session_route as sr  # noqa: E402

E118 = (ROOT / "docs/governanca/E118_FRENTE_FLUXO_ESTUDO_REVISAO_STUDIO.md").read_text(encoding="utf-8")
BLOCOS = json.loads((ROOT / "state/BLOCOS.json").read_text(encoding="utf-8"))
WF = json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))
B9 = [b for b in BLOCOS["blocos"] if b["id"].startswith("B9")]
IDS_DOC = set(re.findall(r"\b(?:NEC|ACH)-FLX-\d+\b", E118.split("## Ligação das necessidades")[0]))
EXTRAS = {"PTE-10", "PTE-14"}  # achados anteriores do mesmo fluxo (E115 a E117) que dependem de decisão ou ato dele


def cobertos(blocos):
    saida = set()
    for b in blocos:
        for g in b.get("gate", []):
            for m in re.findall(r"\[cobre: ([^\]]+)\]", g):
                saida |= {x.strip() for x in m.split(",")}
        for it in b.get("planejados", []):
            saida |= set(it.get("cobre", []))
    return saida


class Cobertura(unittest.TestCase):
    def test_o_documento_tem_as_6_necessidades_e_os_9_achados(self):
        self.assertEqual(IDS_DOC, {f"NEC-FLX-{n}" for n in range(1, 7)} | {f"ACH-FLX-{n}" for n in range(1, 10)})

    def test_todo_id_do_documento_tem_destino_em_algum_gate_e_nao_ha_destino_fantasma(self):
        c = cobertos(B9)
        self.assertEqual(sorted(IDS_DOC - c), [])  # sem destino
        self.assertEqual(sorted(c - IDS_DOC - EXTRAS), [])  # destino que o documento não conhece

    def test_extras_existem_no_plano(self):
        planejados = {p["id"] for b in BLOCOS["blocos"] for p in b.get("planejados", [])}
        self.assertTrue(EXTRAS <= planejados)
        self.assertTrue(EXTRAS <= cobertos(B9))

    def test_contraprova_id_sem_destino_reprova(self):
        b = copy.deepcopy(B9)
        for x in b:
            x["gate"] = [g.replace("ACH-FLX-9", "ACH-FLX-1") for g in x["gate"]]
            for it in x["planejados"]:
                it["cobre"] = [c for c in it.get("cobre", []) if c != "ACH-FLX-9"]
        self.assertIn("ACH-FLX-9", IDS_DOC - cobertos(b))

    def test_decisoes_dele_estao_no_ato_p13(self):
        p13 = next(p for p in WF["owner_priorities"] if p["id"] == "P13")
        self.assertEqual(p13["estado"], "pendente")
        for n in range(1, 7):
            self.assertIn(f"DEC-FLX-{n}", E118)
        self.assertIn("DEC-FLX-1 a DEC-FLX-6", p13["ato"])


class RotasDeLeitura(unittest.TestCase):
    def ids(self, intent):
        r = sr.build(ROOT, intent)
        self.assertEqual(r["situacao"], "pronta")
        return {s["id"]: s for s in r["etapas"]}

    def test_construtor_roda_o_gate_de_ordem_e_consulta_o_e118_e_a_s14(self):
        e = self.ids("engineering")
        self.assertEqual(e["EN8B"]["comando"], "python scripts/bloco_ordem_gate.py --check")
        ordem = list(e)
        self.assertLess(ordem.index("EN8"), ordem.index("EN8B"))
        self.assertLess(ordem.index("EN8B"), ordem.index("EN9"))
        self.assertTrue(e["EN11"]["arquivo"].endswith("E118_FRENTE_FLUXO_ESTUDO_REVISAO_STUDIO.md"))
        self.assertTrue(e["EN12"]["arquivo"].endswith("S14_RUNTIME_OPERACIONAL.md"))
        self.assertTrue(e["EN13"]["arquivo"].endswith("FILA_BLOCOS_CRITICIDADE_20261201.md"))
        for k in ("EN11", "EN12", "EN13"):
            self.assertEqual(len(e[k]["sha256"]), 64)

    def test_agentes_do_run_recebem_o_aviso_de_proposta_e_as_especificacoes_vigentes(self):
        s = self.ids("study")
        self.assertEqual(s["ST10"]["tipo"], "aviso_se")
        self.assertTrue(s["ST10"]["acionada"])
        self.assertIn("PROPOSTA, não vigente", s["ST10"]["mensagem"])
        self.assertIn("S10", s["ST10"]["mensagem"])
        self.assertTrue(s["ST11"]["arquivo"].endswith("S14_RUNTIME_OPERACIONAL.md"))
        self.assertTrue(s["ST12"]["arquivo"].endswith("S18_INTELIGENCIA_MOTIVACIONAL_COACH.md"))
        self.assertTrue(s["ST13"]["arquivo"].endswith("S10_NOTEBOOK_TUTOR.md"))
        self.assertTrue(s["ST14"]["arquivo"].endswith("E118_FRENTE_FLUXO_ESTUDO_REVISAO_STUDIO.md"))
        ordem = list(s)
        self.assertLess(ordem.index("ST9"), ordem.index("ST10"))  # o aviso de gravação pessoal continua o primeiro `aviso_se`

    def test_a_rota_de_estudo_continua_sem_bloqueio_e_a_de_engenharia_roda_o_gate(self):
        self.assertIsNone(sr.build(ROOT, "study")["bloqueio"])
        self.assertIn("EN8B", [s["id"] for s in sr.build(ROOT, "engineering")["etapas"] if s["tipo"] == "executar"])

    def test_contraprova_rota_sem_a_etapa_e_detectada(self):
        from unittest import mock
        rotas = sr.load_routes(ROOT)
        rotas = copy.deepcopy(rotas)
        rotas["study"]["etapas"] = [s for s in rotas["study"]["etapas"] if s["id"] != "ST10"]
        rotas["engineering"]["etapas"] = [s for s in rotas["engineering"]["etapas"] if s["id"] != "EN8B"]
        with mock.patch.object(sr, "load_routes", return_value=rotas):
            with self.assertRaises(KeyError):
                self.ids("study")["ST10"]
            with self.assertRaises(KeyError):
                self.ids("engineering")["EN8B"]


if __name__ == "__main__":
    unittest.main()
