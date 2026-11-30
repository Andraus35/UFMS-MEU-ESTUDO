"""Arquivo de títulos do WORKFLOW de 30/11/2026: o título encurtado na fila tem o texto integral no arquivo, sem seção órfã nem item não entregue."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARCA = " … [arq-20261130]"
WORKFLOW = json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))
ARQ = (ROOT / "docs/governanca/ARQUIVO_TITULOS_WORKFLOW_20261130.md").read_text(encoding="utf-8")
MARCADOS = [i for i in WORKFLOW["work_queue"] if i["title"].endswith(MARCA)]
SECOES = dict(re.findall(r"### (\S+)\n\n(.*?)\n(?=\n###|\Z)", ARQ, flags=re.S))


class ArquivoDeTitulos20261130Test(unittest.TestCase):
    def test_todo_titulo_encurtado_tem_o_texto_integral_no_arquivo(self):
        self.assertGreaterEqual(len(MARCADOS), 6)
        for i in MARCADOS:
            self.assertIn(i["id"], SECOES, i["id"])
            prefixo = i["title"][: -len(MARCA)]
            self.assertTrue(SECOES[i["id"]].strip().startswith(prefixo), i["id"])  # o curto é prefixo do integral
            self.assertGreater(len(SECOES[i["id"]].strip()), len(prefixo), i["id"])  # e o integral é mais longo

    def test_nenhuma_secao_orfa_ou_duplicada(self):
        ids = re.findall(r"^### (\S+)$", ARQ, flags=re.M)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), {i["id"] for i in MARCADOS})

    def test_so_se_arquiva_o_que_ja_foi_entregue(self):
        for i in MARCADOS:
            self.assertTrue((ROOT / i["deliverable"]).is_file(), i["id"])

    def test_o_workflow_ganhou_folga_para_o_start(self):
        self.assertLess(len((ROOT / "state/WORKFLOW.json").read_bytes()), 62 * 1024)


if __name__ == "__main__":
    unittest.main()
