"""Arquivo de campos longos de itens feitos (01/12/2026): o campo encurtado tem o integral no arquivo, sem seção órfã e só em item entregue."""
import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fila_helper  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MARCA = " … [arq-20261201]"
FILA = {i["id"]: i for i in json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))["work_queue"]}
ARQ = (ROOT / "docs/governanca/ARQUIVO_CAMPOS_WORKFLOW_20261201.md").read_text(encoding="utf-8")
SECOES = dict(re.findall(r"### (\S+)\n\n(.*?)\n(?=\n###|\Z)", ARQ, flags=re.S))
MARCADOS = [(i["id"], c, n) for i in FILA.values() for c in ("optional_inputs", "blocking_inputs") for n, t in enumerate(i[c]) if t.endswith(MARCA)]


class ArquivoDeCamposTest(unittest.TestCase):
    def test_todo_campo_encurtado_tem_o_integral_e_nenhuma_secao_e_orfa(self):
        self.assertGreaterEqual(len(MARCADOS), 15)
        self.assertEqual(set(SECOES), {f"{i}#{c}#{n}" for i, c, n in MARCADOS})
        for i, c, n in MARCADOS:
            curto = FILA[i][c][n][: -len(MARCA)]
            integral = fila_helper.campo_integral(FILA[i], c, n)
            self.assertTrue(integral.startswith(curto), (i, c, n))
            self.assertGreater(len(integral), len(curto), (i, c, n))

    def test_so_se_arquiva_o_que_ja_foi_entregue(self):
        for i, c, n in MARCADOS:
            self.assertTrue((ROOT / FILA[i]["deliverable"]).is_file(), i)

    def test_o_helper_devolve_o_proprio_texto_sem_marca(self):
        self.assertEqual(fila_helper.campo_integral({"id": "X", "optional_inputs": ["curto"]}, "optional_inputs"), "curto")

    def test_o_workflow_ganhou_folga(self):
        self.assertLess(len((ROOT / "state/WORKFLOW.json").read_bytes()), 62 * 1024 - 800)


if __name__ == "__main__":
    unittest.main()
