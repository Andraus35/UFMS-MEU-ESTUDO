"""Segundo arquivo de títulos de 30/11/2026 (PR #243): o título encurtado na fila tem o texto integral no arquivo e o helper o devolve inteiro."""
import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fila_helper  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MARCA = " … [arq-20261130b]"
WORKFLOW = json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))
ARQ = (ROOT / "docs/governanca/ARQUIVO_TITULOS_WORKFLOW_20261130B.md").read_text(encoding="utf-8")
MARCADOS = [i for i in WORKFLOW["work_queue"] if i["title"].endswith(MARCA)]
SECOES = dict(re.findall(r"### (\S+)\n\n(.*?)\n(?=\n###|\Z)", ARQ, flags=re.S))


class ArquivoDeTitulos20261130BTest(unittest.TestCase):
    def test_os_seis_itens_do_pedido_dele_foram_arquivados(self):
        self.assertEqual({i["id"] for i in MARCADOS}, {"E1", "E2", "E3", "L2", "S22", "HOOK2"})

    def test_todo_titulo_encurtado_tem_o_texto_integral_no_arquivo(self):
        for i in MARCADOS:
            prefixo = i["title"][: -len(MARCA)]
            self.assertTrue(SECOES[i["id"]].strip().startswith(prefixo), i["id"])
            self.assertGreater(len(SECOES[i["id"]].strip()), len(prefixo), i["id"])
            self.assertEqual(fila_helper.titulo_integral(i), SECOES[i["id"]].strip(), i["id"])

    def test_nenhuma_secao_orfa_ou_duplicada(self):
        ids = re.findall(r"^### (\S+)$", ARQ, flags=re.M)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), {i["id"] for i in MARCADOS})

    def test_so_se_arquiva_o_que_ja_foi_entregue(self):
        for i in MARCADOS:
            self.assertTrue((ROOT / i["deliverable"]).is_file(), i["id"])

    def test_titulo_sem_marca_volta_inalterado_e_marca_sem_secao_falha(self):
        self.assertEqual(fila_helper.titulo_integral({"id": "X", "title": "curto"}), "curto")
        with self.assertRaises(KeyError):
            fila_helper.titulo_integral({"id": "NAO-EXISTE", "title": "x" + MARCA})

    def test_o_workflow_ganhou_folga_para_o_start(self):
        self.assertLess(len((ROOT / "state/WORKFLOW.json").read_bytes()), 62 * 1024)


if __name__ == "__main__":
    unittest.main()
