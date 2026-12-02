"""Gate de validação entre lotes (B9, E118): plano real passa e cada contraprova reprova pelo motivo certo. Offline; dados reais só do plano, recibos SINTÉTICOS."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import lote_validacao_gate as g  # noqa: E402

BLOCOS = json.loads((ROOT / "state/BLOCOS.json").read_text(encoding="utf-8"))
WF = json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))
HEAD = "a" * 40


def b9(b=BLOCOS):
    return next(x for x in b["blocos"] if x["id"] == "B9-FLUXO-ESTUDO-REVISAO")


def lote(b, lid):
    return next(x for x in b9(b)["planejados"] if x["id"] == lid)


def valida(b, lid, raiz):
    """Marca o lote como validado com tudo que o gate exige (arquivo, recibo, gates e scripts), em uma raiz temporária."""
    x = lote(b, lid)
    x["estado"] = "validado"
    x["recibo"] = {"pr": 256, "head": HEAD, "ci": "success", "testes": ["python -m unittest discover -s tests"]}
    x["gates_executados"] = {gt["id"]: "PASS" for gt in x["gates"]}
    (raiz / x["validacao_do_lote"]).parent.mkdir(parents=True, exist_ok=True)
    (raiz / x["validacao_do_lote"]).write_text("ok", encoding="utf-8")
    for s in b9(b)["saidas_probabilisticas"]:
        if s["lote"] == lid:
            (raiz / s["gate_script"]).parent.mkdir(parents=True, exist_ok=True)
            (raiz / s["gate_script"]).write_text("# gate", encoding="utf-8")
    for d in b9(b)["decisoes_dele"]:
        if d["lote"] == lid:
            d["estado"], d["resposta"] = "respondida", "sim"


def wf_com_scope(scope):
    w = copy.deepcopy(WF)
    w["active"]["scope"] = scope
    return w


class PlanoReal(unittest.TestCase):
    def test_plano_real_passa_e_nada_foi_iniciado_sem_decisao_dele(self):
        self.assertEqual(g.verificar(BLOCOS, WF, ROOT), [])
        self.assertEqual([x["estado"] for x in b9()["planejados"]], ["planejado"] * 4)
        self.assertTrue(all(d["estado"] == "pendente" for d in b9()["decisoes_dele"]))  # nada aprovado ainda

    def test_o_b9_e_a_primeira_prioridade_e_a_cadeia_e_a_esperada(self):
        self.assertEqual(BLOCOS["ordem_aprovada"][0], "B9-FLUXO-ESTUDO-REVISAO")
        self.assertEqual([x["id"] for x in b9()["planejados"]], ["FLX-A", "FLX-B", "FLX-C", "FLX-D"])
        self.assertIn("PRINCIPALMENTE na execucao real", b9()["principio"])

    def test_toda_saida_probabilistica_tem_gate_de_execucao_que_falha_fechado(self):
        saidas = b9()["saidas_probabilisticas"]
        self.assertGreaterEqual(len(saidas), 5)
        for s in saidas:
            self.assertEqual(s["falha"], "fechada")
            self.assertTrue(s["gate_de_execucao"] and s["gate_script"])

    def test_cli(self):
        self.assertEqual(g.main(["--check"]), 0)
        self.assertEqual(g.main([]), 2)


class Contraprovas(unittest.TestCase):
    def falha(self, b, w=WF, raiz=ROOT, trecho=None):
        e = g.verificar(b, w, raiz)
        self.assertTrue(e, "devia reprovar")
        if trecho:
            self.assertTrue(any(trecho in x for x in e), e)
        return e

    def test_pular_lote_reprova(self):
        b = copy.deepcopy(BLOCOS)
        lote(b, "FLX-C")["estado"] = "em_andamento"  # B e A não estão validados
        self.falha(b, trecho="sem o lote FLX-B validado")

    def test_iniciar_o_seguinte_sem_o_anterior_validado_reprova(self):
        b = copy.deepcopy(BLOCOS)
        lote(b, "FLX-B")["estado"] = "em_andamento"
        self.falha(b, wf_com_scope("Lote B9-FLUXO-ESTUDO-REVISAO FLX-B: x"), trecho="sem o lote FLX-A validado")

    def test_validado_exige_arquivo_recibo_e_gates(self):
        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            b = copy.deepcopy(BLOCOS)
            x = lote(b, "FLX-A")
            x["estado"] = "validado"
            for d in b9(b)["decisoes_dele"]:
                if d["lote"] == "FLX-A":
                    d["estado"], d["resposta"] = "respondida", "sim"
            e = self.falha(b, raiz=raiz)
            for trecho in ("sem o arquivo de validação", "sem recibo completo", "sem PASS em cada gate", "sem o script do gate"):
                if trecho == "sem o script do gate":
                    continue  # FLX-A não produz saída probabilística
                self.assertTrue(any(trecho in y for y in e), (trecho, e))
            valida(b, "FLX-A", raiz)
            self.assertEqual(g.verificar(b, wf_com_scope("Lote B1-PONTE-5: x"), raiz), [])

    def test_recibo_malformado_reprova(self):
        for mut in ({"pr": 0}, {"pr": True}, {"head": "abc"}, {"head": "A" * 40}, {"ci": "failure"}, {"ci": None}, {"testes": []}, {"testes": [""]}):
            with self.subTest(mut=mut), tempfile.TemporaryDirectory() as t:
                raiz = Path(t)
                b = copy.deepcopy(BLOCOS)
                valida(b, "FLX-A", raiz)
                lote(b, "FLX-A")["recibo"].update(mut)
                self.falha(b, wf_com_scope("Lote B1-PONTE-5: x"), raiz, "sem recibo completo")

    def test_gate_sem_pass_ou_faltando_reprova(self):
        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            b = copy.deepcopy(BLOCOS)
            valida(b, "FLX-A", raiz)
            lote(b, "FLX-A")["gates_executados"]["A1"] = "FAIL"
            self.falha(b, wf_com_scope("Lote B1-PONTE-5: x"), raiz, "sem PASS")
            lote(b, "FLX-A")["gates_executados"] = {}
            self.falha(b, wf_com_scope("Lote B1-PONTE-5: x"), raiz, "sem PASS")

    def test_lote_que_produz_saida_validado_exige_o_script_do_gate_de_execucao(self):
        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            b = copy.deepcopy(BLOCOS)
            valida(b, "FLX-A", raiz)
            valida(b, "FLX-B", raiz)
            (raiz / "scripts/mensagem_fase_gate.py").unlink()
            self.falha(b, wf_com_scope("Lote B1-PONTE-5: x"), raiz, "sem o script do gate de execução")

    def test_decisao_dele_pendente_impede_comecar(self):
        b = copy.deepcopy(BLOCOS)
        lote(b, "FLX-A")["estado"] = "em_andamento"
        self.falha(b, wf_com_scope("Lote B9-FLUXO-ESTUDO-REVISAO FLX-A: x"), trecho="decisão dele D1 ainda não respondida")

    def test_dois_em_andamento_ou_cadeia_quebrada_reprova(self):
        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            b = copy.deepcopy(BLOCOS)
            valida(b, "FLX-A", raiz)
            lote(b, "FLX-B")["estado"] = lote(b, "FLX-C")["estado"] = "em_andamento"
            e = self.falha(b, wf_com_scope("Lote B9-FLUXO-ESTUDO-REVISAO FLX-B: x"), raiz, "mais de um lote em andamento")
            self.assertTrue(any("sem o lote FLX-B validado" in x for x in e), e)
        b = copy.deepcopy(BLOCOS)
        lote(b, "FLX-C")["depende_de"] = ["FLX-A"]  # atalho
        self.falha(b, trecho="não depende do lote anterior FLX-B")

    def test_scope_do_workflow_precisa_nomear_o_lote_em_andamento(self):
        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            b = copy.deepcopy(BLOCOS)
            for d in b9(b)["decisoes_dele"]:
                if d["lote"] == "FLX-A":
                    d["estado"], d["resposta"] = "respondida", "sim"
            lote(b, "FLX-A")["estado"] = "em_andamento"
            self.assertEqual(g.verificar(b, wf_com_scope("Lote B9-FLUXO-ESTUDO-REVISAO FLX-A: especificacao"), raiz), [])
            self.falha(b, wf_com_scope("Lote B1-PONTE-5: ponte"), raiz, "frente paralela")  # em andamento e o WORKFLOW em outra frente
            self.falha(b, wf_com_scope("Lote B9-FLUXO-ESTUDO-REVISAO FLX-B: pulou"), raiz, "nomeia")  # scope aponta outro lote

    def test_principio_matriz_gates_e_estados_sao_obrigatorios(self):
        for caminho, trecho in ((lambda b: b9(b).pop("principio"), "sem `principio`"), (lambda b: b9(b).pop("saidas_probabilisticas"), "sem `saidas_probabilisticas`"),
                                (lambda b: lote(b, "FLX-B").pop("gates"), "sem gates determinísticos"), (lambda b: lote(b, "FLX-A").update(estado="feito"), "estado fora"),
                                (lambda b: b9(b)["saidas_probabilisticas"][0].update(falha="aberta"), "falha: fechada"),
                                (lambda b: lote(b, "FLX-A").update(validacao_do_lote="docs/x.md"), "fora do padrão"),
                                (lambda b: b9(b)["saidas_probabilisticas"].__delitem__(slice(None)), "sem `saidas_probabilisticas`")):
            with self.subTest(trecho=trecho):
                b = copy.deepcopy(BLOCOS)
                caminho(b)
                self.falha(b, trecho=trecho)

    def test_lote_que_produz_saida_sem_gate_na_matriz_reprova(self):
        b = copy.deepcopy(BLOCOS)
        b9(b)["saidas_probabilisticas"] = [s for s in b9(b)["saidas_probabilisticas"] if s["lote"] != "FLX-C"]
        self.falha(b, trecho="FLX-C: produz saída probabilística sem gate de execução")


if __name__ == "__main__":
    unittest.main()
