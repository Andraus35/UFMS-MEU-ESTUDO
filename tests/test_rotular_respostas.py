"""PTE-03 / PP-06: a ferramenta de rotulagem grava só vereditos, retoma de onde parou e não vaza texto do Notebook para o resumo."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import notebook_gates  # noqa: E402
import rotular_respostas as r  # noqa: E402

SEGREDO = "TEXTO_SECRETO_DO_NOTEBOOK_123"
FAKE = [("n1x-fonte", SEGREDO + " primeira", True), ("n1x-questao", SEGREDO + " segunda", False), ("n1x-contraprova", SEGREDO + " terceira", True)]


def respostas(seq):
    it = iter(seq)
    return lambda _p: next(it)


class RotularTests(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.arq = Path(self.d.name) / "rotulos.json"
        self.addCleanup(self.d.cleanup)

    def test_grava_so_vereditos_e_nao_o_texto(self):
        saida = []
        with mock.patch.object(r, "candidatas", return_value=FAKE):
            n = r.rotular("x", self.arq, entrada_fn=respostas(["ok"] * 6 + ["ok", "falha", "ok", "ok", "ok", "ok"]), saida_fn=saida.append, limite=2)
        self.assertEqual(n, 2)
        bruto = self.arq.read_text(encoding="utf-8")
        self.assertNotIn(SEGREDO, bruto)
        dados = json.loads(bruto)
        self.assertEqual([x["nome"] for x in dados], ["n1x-fonte", "n1x-questao"])
        self.assertEqual(set(dados[0]), {"nome", "rubrica", "triagem_limpa"})
        self.assertEqual(set(dados[0]["rubrica"]), set(notebook_gates.CRITERIOS_RUBRICA))
        self.assertTrue(any(SEGREDO in s for s in saida))  # o texto só aparece no terminal dele

    def test_retoma_de_onde_parou_e_resposta_invalida_pergunta_de_novo(self):
        with mock.patch.object(r, "candidatas", return_value=FAKE):
            r.rotular("x", self.arq, entrada_fn=respostas(["ok"] * 6), saida_fn=lambda *_: None, limite=1)
            n = r.rotular("x", self.arq, entrada_fn=respostas(["talvez", "ok"] + ["ok"] * 5 + ["sair"]), saida_fn=lambda *_: None)
        nomes = [x["nome"] for x in json.loads(self.arq.read_text(encoding="utf-8"))]
        self.assertEqual(nomes, ["n1x-fonte", "n1x-questao"])
        self.assertEqual(n, 1)

    def test_sair_no_meio_nao_grava_resposta_incompleta(self):
        with mock.patch.object(r, "candidatas", return_value=FAKE):
            n = r.rotular("x", self.arq, entrada_fn=respostas(["ok", "ok", "sair"]), saida_fn=lambda *_: None)
        self.assertEqual(n, 0)
        self.assertEqual(json.loads(self.arq.read_text(encoding="utf-8")), [])

    def test_resumo_nao_tem_texto_e_calibrar_so_vale_com_n_e_classes(self):
        rot = [{"nome": f"n{i}", "rubrica": {c: ("falha" if i % 2 else "ok") for c in notebook_gates.CRITERIOS_RUBRICA}, "triagem_limpa": bool(i % 3)} for i in range(6)]
        res = r.resumo(rot)
        self.assertEqual(res["n"], 6)
        self.assertFalse(res["calibracao"]["suficiente"])  # n abaixo de 30
        self.assertNotIn(SEGREDO, json.dumps(res))

    def test_candidatas_reais_vem_so_de_respondidas_conferidas(self):
        # contraprova: sem clone do entrada a lista é vazia (não inventa respostas)
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(r.candidatas(t), [])


if __name__ == "__main__":
    unittest.main()
