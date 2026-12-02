"""AUD-01: formato canônico de state/WORKFLOW.json (só formatação; mesmo conteúdo, folga do START sem subir o limite)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import workflow_format as wf  # noqa: E402

LIMITE_START = 64 * 1024


class FormatoTest(unittest.TestCase):
    def test_o_arquivo_real_esta_no_formato_canonico_e_com_folga(self):
        bruto = (ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8")
        self.assertEqual(bruto, wf.dumps(json.loads(bruto)))  # todo escritor usa o mesmo formato
        self.assertLess(len(bruto.encode()), LIMITE_START - 10000, len(bruto.encode()))  # folga real, sem subir o limite do START

    def test_o_conteudo_e_identico_ao_do_formato_antigo_e_a_ordem_das_chaves_se_mantem(self):
        dado = json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))
        antigo = json.dumps(dado, ensure_ascii=False, indent=2) + "\n"
        self.assertEqual(json.loads(antigo), json.loads(wf.dumps(dado)))
        self.assertEqual(list(json.loads(antigo)), list(json.loads(wf.dumps(dado))))
        self.assertLess(len(wf.dumps(dado)), len(antigo) - 5000)

    def test_cada_item_da_fila_ocupa_uma_linha(self):
        dado = {"a": 1, "work_queue": [{"id": "X", "l": [1, 2]}, {"id": "Y", "l": []}], "z": {"k": [3]}}
        texto = wf.dumps(dado)
        self.assertEqual(json.loads(texto), dado)
        self.assertEqual([l for l in texto.splitlines() if '"id"' in l], ['    {"id": "X", "l": [1, 2]},', '    {"id": "Y", "l": []}'])

    def test_fila_vazia_ou_ausente_e_valida(self):
        for d in ({"a": 1}, {"a": 1, "work_queue": []}, {"work_queue": [{"id": "X"}]}, {}):
            self.assertEqual(json.loads(wf.dumps(d)), d)

    def test_acentos_ficam_como_estao_sem_escape(self):
        self.assertIn("ação", wf.dumps({"work_queue": [{"t": "ação"}]}))

    def test_o_recibo_do_merge_grava_no_formato_canonico(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            subprocess.run(["git", "init", "-q", str(raiz)], check=True)
            for rel in ("state/WORKFLOW.json", "ROADMAP.md", "memory/HANDOFF.md", "docs/governanca/STATUS_BRANCHES_RECONCILIADO_20261105.md"):
                (raiz / rel).parent.mkdir(parents=True, exist_ok=True)
                (raiz / rel).write_text((ROOT / rel).read_text(encoding="utf-8"), encoding="utf-8")
            ativo = json.loads((raiz / "state/WORKFLOW.json").read_text(encoding="utf-8"))["active"]
            r = subprocess.run([sys.executable, str(ROOT / "scripts/record_merge_receipt.py"), "--root", str(raiz), "--merged-pr", str(ativo["pr_number"]), "--merged-sha", "a" * 40,
                                "--new-task", "RM-09", "--new-scope", ativo["scope"], "--new-branch", "b", "--new-pr", "999", "--apply"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr[-300:])
            bruto = (raiz / "state/WORKFLOW.json").read_text(encoding="utf-8")
            self.assertEqual(bruto, wf.dumps(json.loads(bruto)))


if __name__ == "__main__":
    unittest.main()
