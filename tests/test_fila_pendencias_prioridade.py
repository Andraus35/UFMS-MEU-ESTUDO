"""Lote B-FILA-PENDENCIAS (30/11/2026): toda pendência tem item na fila, prioridade e criticidade coerentes com o documento e bloco."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WF = json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))
BL = json.loads((ROOT / "state/BLOCOS.json").read_text(encoding="utf-8"))
DOC = (ROOT / "docs/governanca/FILA_PENDENCIAS_PRIORIDADE_20261130.md").read_text(encoding="utf-8")
PEND = [i for i in WF["work_queue"] if i["id"].startswith("PEND-")]
LINHAS = {m.group(1): m.groups() for m in re.finditer(r"^\| \d+ \| (PEND-\d+) [^|]*\| (P\d) \| (CRITICA|ALTA|MEDIA|BAIXA) \| (B\d) \|", DOC, re.M)}


class FilaPendenciasTests(unittest.TestCase):
    def test_nove_itens_em_ordem_de_prioridade(self):
        self.assertEqual([i["id"] for i in PEND], ["PEND-%02d" % n for n in (1, 2, 4, 3, 5, 6, 7, 8, 9)])  # 01/12/2026: PEND-04 antes de PEND-03 (ordem dele)
        prioridades = [int(re.match(r"\[P(\d) ", i["title"]).group(1)) for i in PEND]
        self.assertEqual(prioridades, sorted(prioridades))

    def test_titulo_documento_e_bloco_concordam(self):
        for i in PEND:
            m = re.match(r"\[(P\d) (CRITICA|ALTA|MEDIA|BAIXA)\] ", i["title"])
            self.assertIsNotNone(m, i["id"])
            _, prio, crit, bloco = LINHAS[i["id"]]
            self.assertEqual((m.group(1), m.group(2)), (prio, crit), i["id"])
            dono = [b["id"] for b in BL["blocos"] if i["id"] in b["itens"]]
            self.assertEqual(len(dono), 1, i["id"])
            self.assertTrue(dono[0].startswith(bloco + "-"), i["id"])

    def test_todo_item_pendente_da_fila_esta_no_documento(self):
        for i in WF["work_queue"]:
            if i["id"].startswith(("PEND-", "PP-")) and not (ROOT / i["deliverable"]).exists():
                self.assertIn(i["id"], DOC, i["id"])

    def test_a_entrega_so_existe_quando_o_trabalho_for_feito(self):
        feitos = {"PEND-02", "PEND-03", "PEND-04", "PEND-06"}  # E92, E93, E98 e E94 (01/12/2026)
        for i in PEND:
            self.assertEqual((ROOT / i["deliverable"]).exists(), i["id"] in feitos, i["id"])

    def test_workflow_cabe_no_limite_do_start(self):
        self.assertLess(len((ROOT / "state/WORKFLOW.json").read_bytes()), 64 * 1024 - 2000)


if __name__ == "__main__":
    unittest.main()
