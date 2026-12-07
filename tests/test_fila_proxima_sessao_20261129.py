"""Auditoria de fim de sessão (29/11/2026): a fila que a próxima sessão herda. Ordem decidida pelo proprietário e persistência dos títulos arquivados."""
import copy
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import fila_helper  # noqa: E402
import next_task  # noqa: E402

WORKFLOW = json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))
FILA = {i["id"]: i for i in WORKFLOW["work_queue"]}
IDS = [i["id"] for i in WORKFLOW["work_queue"]]
SIMULADOS = {"CANAL-H3-OBSERVAR", "HOOKS-SESSAO-VALIDAR", "CANAL-C5-C6", "PASSAGEM-AUDITORIA", "PP-14", "PP-17"}  # a sequência é simulada do zero, mesmo depois de a entrega real existir (E82 existe desde 29/11/2026)


def proximo_com_entregas(extras):
    """Simula o `next_task`: uma raiz temporária onde existem as entregas já feitas mais as de `extras`."""
    with tempfile.TemporaryDirectory() as d:
        for i in WORKFLOW["work_queue"]:
            existe = (ROOT / i["deliverable"]).is_file() and i["id"] not in SIMULADOS  # os itens simulados só existem se vierem em `extras`
            if existe or i["id"] in extras:
                alvo = Path(d) / i["deliverable"]
                alvo.parent.mkdir(parents=True, exist_ok=True)
                alvo.write_text("x", encoding="utf-8")
        r = next_task.queue_status(Path(d), WORKFLOW)
    return (r["proximo"] or {}).get("id")


class OrdemDaProximaSessaoTest(unittest.TestCase):
    def test_itens_novos_vem_antes_do_pp_01_e_na_ordem(self):
        k = IDS.index("PIL-00")  # 06/12/2026: as tarefas PIL-* ficam entre BUSCA-RETIFICACAO e o PP-01
        self.assertEqual(IDS[k - 6:k], ["CANAL-H3-OBSERVAR", "HOOKS-SESSAO-VALIDAR", "CANAL-C5-C6", "PASSAGEM-AUDITORIA", "PONTE-PROVA", "BUSCA-RETIFICACAO"])  # 30/11/2026: os hooks de sessão antes do C6; PONTE-PROVA (E85) é o fecho da ponte, depois de PP-05 e PP-06
        self.assertEqual(FILA["CANAL-C5-C6"]["depends_on"], ["CANAL-H3-OBSERVAR", "HOOKS-SESSAO-VALIDAR"])
        self.assertEqual(FILA["HOOKS-SESSAO-VALIDAR"]["depends_on"], ["CANAL-H3-OBSERVAR"])
        self.assertEqual(FILA["HOOKS-SESSAO-VALIDAR"]["deliverable"], "docs/governanca/E84_HOOKS_DE_SESSAO_VALIDADOS.md")
        self.assertEqual(FILA["CANAL-H3-OBSERVAR"]["depends_on"], [])
        for k_ in ("CANAL-H3-OBSERVAR", "CANAL-C5-C6"):
            self.assertEqual(FILA[k_]["blocking_inputs"], [])
            self.assertEqual(FILA[k_]["roadmap_task"], "RM-09")
            self.assertTrue(re.fullmatch(r"docs/governanca/E8[2-3]_[A-Z0-9_]+\.md", FILA[k_]["deliverable"]))
            self.assertTrue((ROOT / FILA[k_]["deliverable"]).is_file())  # E82 e E83 entregues em 29 e 30/11/2026

    def test_ponte_prova_esta_na_fila_com_os_tres_criterios_e_o_bloqueio_dele(self):  # pedido do proprietário, 30/11/2026
        i = FILA["PONTE-PROVA"]
        self.assertEqual(i["deliverable"], "docs/governanca/E85_PROVA_DA_PONTE.md")
        self.assertFalse((ROOT / i["deliverable"]).exists())  # só existe quando a ponte for provada
        for criterio in ("EFETIVO", "EFICAZ", "EFICIENTE"):
            self.assertIn(criterio, i["title"])
        self.assertIn("n>=20", i["title"])
        self.assertEqual(i["depends_on"], ["CANAL-C5-C6"])  # PP-05 e PP-06 ficam no fim da fila (coesão documental): entram no bloqueio
        self.assertTrue(i["blocking_inputs"] and "PP-05" in i["blocking_inputs"][0] and "PP-06" in i["blocking_inputs"][0] and "limiares" in i["blocking_inputs"][0])
        self.assertLess(IDS.index("PONTE-PROVA"), IDS.index("PP-01"))

    def test_a_sequencia_da_proxima_sessao_segue_a_ordem_decidida(self):
        self.assertEqual(proximo_com_entregas(set()), "CANAL-H3-OBSERVAR")
        self.assertEqual(proximo_com_entregas({"CANAL-H3-OBSERVAR"}), "HOOKS-SESSAO-VALIDAR")
        self.assertEqual(proximo_com_entregas({"CANAL-H3-OBSERVAR", "HOOKS-SESSAO-VALIDAR"}), "CANAL-C5-C6")
        self.assertEqual(proximo_com_entregas({"CANAL-H3-OBSERVAR", "HOOKS-SESSAO-VALIDAR", "CANAL-C5-C6"}), "PASSAGEM-AUDITORIA")  # pedido dele de 30/11: o hook de contexto vem antes do PP-14; PP-11 e PP-10 esperam os blocos
        self.assertEqual(proximo_com_entregas({"CANAL-H3-OBSERVAR", "HOOKS-SESSAO-VALIDAR", "CANAL-C5-C6", "PASSAGEM-AUDITORIA"}), "PP-14")  # 07/12/2026: PIL-07 entregue offline (scripts/treino_adversarial.py); segue o PP-14 (antes, 06/12: PIL-07)
        self.assertEqual(proximo_com_entregas({"CANAL-H3-OBSERVAR", "HOOKS-SESSAO-VALIDAR", "CANAL-C5-C6", "PASSAGEM-AUDITORIA", "PIL-07"}), "PP-14")  # E90 entregue em 30/11: segue o PP-14 (bloco 4)
        self.assertEqual(proximo_com_entregas({"CANAL-H3-OBSERVAR", "HOOKS-SESSAO-VALIDAR", "CANAL-C5-C6", "PASSAGEM-AUDITORIA", "PIL-07", "PP-14"}), "PP-17")  # E74 entregue em 30/11: segue o PP-17 (toca .claude/)

    def test_aprovacoes_de_29_11_estao_registradas_e_a_ordem_dos_blocos_vale(self):  # 30/11/2026: ordem dele por blocos (4, 3, 5)
        self.assertEqual(FILA["PP-14"]["blocking_inputs"], [])
        self.assertEqual(FILA["PP-17"]["blocking_inputs"], [])  # aprovado em 29/11 (toca .claude/): livre depois do PP-14, no mesmo bloco 4
        self.assertEqual(FILA["PP-17"]["depends_on"], ["PP-14"])
        self.assertIn("aprovado por ele em 29/11/2026", FILA["PP-17"]["optional_inputs"][0])
        self.assertIn(".claude/", fila_helper.campo_integral(FILA["PP-17"], "optional_inputs"))
        self.assertEqual(FILA["PP-11"]["blocking_inputs"], [])  # PP-11 (E72) entregue em 30/11 depois do Bloco 4; a aprovação de 29/11 ficou no insumo opcional
        self.assertIn("aprovado por ele em 29/11/2026", fila_helper.campo_integral(FILA["PP-11"], "optional_inputs"))
        self.assertIn("edital/", fila_helper.campo_integral(FILA["PP-11"], "optional_inputs"))

    def test_pp_10_foi_feito_depois_dos_blocos_4_e_3(self):
        self.assertLess(IDS.index("PP-10"), IDS.index("PP-11"))  # a posição na fila não é a ordem de trabalho: a ordem está em state/BLOCOS.json
        self.assertEqual(FILA["PP-10"]["blocking_inputs"], [])  # o bloqueio dos Blocos 4 e 3 foi cumprido (E88 e E87)
        self.assertIn("E88 e E87", fila_helper.campo_integral(FILA["PP-10"], "optional_inputs"))
        self.assertTrue((ROOT / FILA["PP-10"]["deliverable"]).is_file())

    def test_p10_esta_feito_e_o_escopo_ativo_nao_nega_o_que_foi_tocado(self):
        p10 = next(o for o in WORKFLOW["owner_priorities"] if o["id"] == "P10")
        self.assertEqual(p10["estado"], "feito")
        escopo = WORKFLOW["active"]["scope"]
        if escopo.startswith(("Lote CANAL-H3-C5-C6", "Lote CANAL-C6", "Lote UNIFICAR-FILA", "Lote B3-FONTE-EDITAL", "Lote B5-QUALIDADE-ADVERSARIAL", "Lote B-FILA-PENDENCIAS", "Lote B4-ROTEIRO-ATOS", "Lote B4-HOOKS-AUDITORIA", "Lote B1-PONTE", "Lote B6-HIGIENE-BOOTSTRAP", "Lote B9")):  # PR #238 (C6) também não toca .claude/
            # PR #236 (E82/E83): não toca .claude/; o escopo tem de dizer isso e nada mais falso (o #235 tocou .claude/ e o escopo dele dizia o contrário: A6)
            self.assertIn("sem tocar agents/, AGENTS.md, PRODUCT.md nem .claude/", escopo)
        else:
            self.assertIn(".claude/", escopo)
            self.assertTrue("pedido expresso" in escopo or "autorizacao expressa" in escopo)  # #235: pedido; #237: autorização expressa (30/11)
            self.assertNotIn("sem tocar agents/, AGENTS.md, PRODUCT.md nem .claude/", escopo)
        self.assertNotIn("n1_executar", escopo)

    def test_workflow_tem_folga_para_a_proxima_sessao(self):
        tamanho = len((ROOT / "state/WORKFLOW.json").read_bytes())
        self.assertLess(tamanho, 64 * 1024 - 2000, tamanho)


class ArquivoDeTitulosTest(unittest.TestCase):
    ARQ = (ROOT / "docs/governanca/ARQUIVO_TITULOS_WORKFLOW_20261129B.md").read_text(encoding="utf-8")

    def test_todo_titulo_encurtado_tem_o_texto_integral_no_arquivo(self):
        marcados = [i for i in WORKFLOW["work_queue"] if i["title"].endswith("[arq-20261129b]")]
        self.assertGreaterEqual(len(marcados), 20)
        secoes = dict(re.findall(r"### (\S+)\n\n(.*?)\n(?=\n###|\Z)", self.ARQ, flags=re.S))
        for i in marcados:
            self.assertIn(i["id"], secoes, i["id"])
            prefixo = i["title"][: -len(" … [arq-20261129b]")]
            self.assertTrue(secoes[i["id"]].strip().startswith(prefixo), i["id"])
            self.assertGreater(len(secoes[i["id"]].strip()), len(prefixo), i["id"])

    def test_nenhuma_secao_do_arquivo_ficou_orfa_ou_duplicada(self):
        ids_secao = re.findall(r"^### (\S+)$", self.ARQ, flags=re.M)
        self.assertEqual(len(ids_secao), len(set(ids_secao)))
        marcados = {i["id"] for i in WORKFLOW["work_queue"] if i["title"].endswith("[arq-20261129b]")}
        self.assertEqual(set(ids_secao), marcados)

    def test_itens_arquivados_ja_estao_feitos(self):
        for i in WORKFLOW["work_queue"]:
            if i["title"].endswith("[arq-20261129b]"):
                self.assertTrue((ROOT / i["deliverable"]).is_file(), i["id"])  # só se arquiva o que já foi entregue


if __name__ == "__main__":
    unittest.main()
