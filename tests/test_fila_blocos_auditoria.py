"""Plano de blocos da auditoria de 01/12/2026: `state/BLOCOS.json` x documento de classificação x `next_task.py` (itens planejados AUD-01 a AUD-17)."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import next_task  # noqa: E402

BLOCOS = json.loads((ROOT / "state/BLOCOS.json").read_text(encoding="utf-8"))
WORKFLOW = json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))
DOC = (ROOT / "docs/governanca/FILA_BLOCOS_CRITICIDADE_20261201.md").read_text(encoding="utf-8")
PRIO = {"CRITICA": "P0", "ALTA": "P1", "MEDIA": "P2", "BAIXA": "P3"}
IMPORTANCIAS = {"MAXIMA", "ALTA", "MEDIA", "BAIXA"}


def planejados(b: dict) -> list:
    return [p for x in b["blocos"] for p in x.get("planejados", [])]


def problemas(b: dict, fila_ids: set) -> list:
    """Pura: lista de problemas do plano; vazia quando está correto."""
    erros, ordem = [], {x["id"]: x["ordem"] for x in b["blocos"]}
    ids = [p["id"] for p in planejados(b)]
    if len(ids) != len(set(ids)):
        erros.append("item planejado repetido")
    for i in ids:
        if i in fila_ids:
            erros.append(f"{i} está nos planejados e na fila")
    conhecidos = set(ids) | fila_ids
    for x in b["blocos"]:
        c = x.get("classificacao") or {}
        if PRIO.get(c.get("criticidade")) != c.get("prioridade") and not c.get("prioridade_por_decisao"):
            erros.append(f"{x['id']}: prioridade não confere com a criticidade")
        if c.get("importancia") not in IMPORTANCIAS:
            erros.append(f"{x['id']}: importância inválida")
        for d in c.get("depende_de_blocos", []):
            if d not in ordem or ordem[d] >= x["ordem"]:
                erros.append(f"{x['id']}: depende de {d}, que não vem antes")
        for p in x.get("planejados", []):
            if PRIO.get(p.get("criticidade")) is None or p.get("importancia") not in IMPORTANCIAS:
                erros.append(f"{p['id']}: criticidade ou importância inválida")
            for d in p.get("depende_de", []):
                if d not in conhecidos:
                    erros.append(f"{p['id']}: depende de {d}, que não existe")
            if not p.get("origem"):
                erros.append(f"{p['id']}: sem origem (achado da auditoria)")
    return erros


class PlanoDeBlocosDaAuditoriaTest(unittest.TestCase):
    def test_plano_real_sem_problemas(self):
        self.assertEqual(problemas(BLOCOS, {i["id"] for i in WORKFLOW["work_queue"]}), [])

    def test_os_17_itens_da_auditoria_e_os_4_da_ponte_existem_uma_vez(self):
        self.assertEqual(sorted(p["id"] for p in planejados(BLOCOS)), [f"AUD-{n:02d}" for n in range(5, 18)] + [f"FLX-{c}" for c in "ABCD"] + [f"PTE-{n:02d}" for n in range(1, 15)])  # PTE-08 a PTE-14: E115 e E116 (02/12/2026); AUD-01 a AUD-04 foram promovidos à fila (lote B6, 02/12/2026)
        self.assertTrue({f"AUD-{n:02d}" for n in range(1, 5)} <= {i["id"] for i in WORKFLOW["work_queue"]})

    def test_ordem_e_topologica_e_os_novos_blocos_existem(self):
        self.assertEqual(BLOCOS["ordem_aprovada"][:4], ["B9-FLUXO-ESTUDO-REVISAO", "B4-GOVERNANCA-PRIVACIDADE", "B3-FONTE-EDITAL", "B1-PONTE"])  # 02/12/2026: B9 passa à frente por decisão dele; 01/12/2026: ponte antes dos demais
        for novo in ("B6-HIGIENE-BOOTSTRAP", "B7-EDITAL-CANONICO", "B8-HOOKS-SESSAO"):
            self.assertIn(novo, BLOCOS["ordem_aprovada"])

    def test_o_pte_07_e_o_proximo_planejado_e_a_regra_de_promocao_existe(self):
        d = next_task.compute(ROOT)["blocos"]
        self.assertEqual(d["proximo_planejado"], {"bloco": "B1-PONTE", "item": "PTE-07"})  # decisão dele de 01/12/2026: ponte primeiro; depois dela o AUD-01 abre o B6
        self.assertIn("Nunca promover item sem folga", BLOCOS["regra_de_promocao"])

    def test_nenhum_item_planejado_foi_promovido_sem_folga(self):  # o guard de folga do WORKFLOW é do E92 (62 KiB menos 800); promover é tarefa do AUD-01
        self.assertLess(len((ROOT / "state/WORKFLOW.json").read_bytes()), 62 * 1024 - 800)
        ids = {i["id"] for i in WORKFLOW["work_queue"]}
        self.assertFalse([p["id"] for p in planejados(BLOCOS) if p["id"] in ids])

    def test_o_documento_cita_todos_os_blocos_e_itens_e_a_cobertura(self):
        for x in BLOCOS["blocos"]:
            self.assertIn(x["id"], DOC)
        for n in range(1, 18):
            self.assertIn(f"AUD-{n:02d}", DOC)
        for n in range(1, 8):
            self.assertIn(f"PTE-{n:02d}", DOC)
        self.assertIn("Cobertura: cada achado da auditoria tem destino", DOC)
        self.assertNotRegex(DOC, r"\b\d+\s?%")  # nenhum percentual inventado

    # contraprovas
    def test_prioridade_que_nao_confere_reprova(self):
        import copy
        b = copy.deepcopy(BLOCOS)
        next(x for x in b["blocos"] if x["id"] == "B6-HIGIENE-BOOTSTRAP")["classificacao"]["prioridade"] = "P3"
        self.assertTrue(any("não confere" in e for e in problemas(b, set())))

    def test_dependencia_de_bloco_que_vem_depois_reprova(self):
        import copy
        b = copy.deepcopy(BLOCOS)
        next(x for x in b["blocos"] if x["id"] == "B6-HIGIENE-BOOTSTRAP")["classificacao"]["depende_de_blocos"] = ["B8-HOOKS-SESSAO"]
        self.assertTrue(any("não vem antes" in e for e in problemas(b, set())))

    def test_planejado_sem_origem_ou_dependencia_inexistente_reprova(self):
        import copy
        b = copy.deepcopy(BLOCOS)
        p = next(x for x in b["blocos"] if x["id"] == "B5-QUALIDADE-ADVERSARIAL")["planejados"][1]
        p["origem"] = ""
        p["depende_de"] = ["AUD-99"]
        e = problemas(b, set())
        self.assertTrue(any("sem origem" in x for x in e) and any("AUD-99" in x for x in e))

    def test_item_planejado_que_ja_esta_na_fila_reprova(self):
        self.assertTrue(any("nos planejados e na fila" in e for e in problemas(BLOCOS, {"AUD-05"})))


if __name__ == "__main__":
    unittest.main()
