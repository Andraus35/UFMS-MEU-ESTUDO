"""Unificação da fila em 5 blocos validados inteiros (decisão do proprietário, 30/11/2026): `state/BLOCOS.json` x `state/WORKFLOW.json` x `next_task.py`."""
import copy
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fila_helper  # noqa: E402
import next_task  # noqa: E402

BLOCOS = json.loads((ROOT / "state/BLOCOS.json").read_text(encoding="utf-8"))
WORKFLOW = json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))
IDS_BLOCOS = ["B9A-FLUXO-ESPECIFICACAO", "B9B-FLUXO-GATES-CODIGO", "B9C-FLUXO-STUDIO-CANAL", "B9E-POLITICA-QUESTAO", "B4-GOVERNANCA-PRIVACIDADE", "B3-FONTE-EDITAL", "B1-PONTE", "B9D-FLUXO-MEDICAO-DADOS", "B6-HIGIENE-BOOTSTRAP", "B5-QUALIDADE-ADVERSARIAL", "B2-CICLO-REAL", "B7-EDITAL-CANONICO", "B8-HOOKS-SESSAO"]  # 01/12/2026: auditoria (B6 a B8) e decisão dele: a ponte (B1) passa à frente; os demais em ordem topológica


def validar(blocos: dict, workflow: dict, pendentes: list) -> list:
    """Pura: lista de problemas da estrutura de blocos; vazia quando está correta."""
    erros = []
    lista = blocos.get("blocos", [])
    ids_fila = {i["id"] for i in workflow["work_queue"]}
    if [b["id"] for b in sorted(lista, key=lambda b: b["ordem"])] != blocos.get("ordem_aprovada"):
        erros.append("a ordem dos blocos difere de `ordem_aprovada`")
    if sorted(b["ordem"] for b in lista) != list(range(1, len(lista) + 1)):
        erros.append("as ordens dos blocos não são 1..N")
    vistos = {}
    for b in lista:
        for campo in ("id", "titulo", "roadmap", "itens", "gate", "validacao"):
            if campo == "itens" and b.get("planejados"):
                continue  # 01/12/2026: bloco só com itens planejados (ainda fora do WORKFLOW por falta de folga) é aceito no plano
            if not b.get(campo):
                erros.append(f"{b.get('id')}: sem {campo}")
        if not re.fullmatch(r"docs/governanca/E(8[5-9]|1[0-9]{2})_[A-Z0-9_]+\.md", b.get("validacao", "")):
            erros.append(f"{b['id']}: entrega de validação fora do padrão E85 a E89 ou E100 a E199")
        for i in b.get("itens", []):
            if i not in ids_fila:
                erros.append(f"{b['id']}: item {i} não existe na fila")
            if i in vistos:
                erros.append(f"item {i} está em dois blocos ({vistos[i]} e {b['id']})")
            vistos[i] = b["id"]
    validacoes = [b.get("validacao") for b in lista]
    if len(set(validacoes)) != len(validacoes):
        erros.append("duas validações de bloco repetidas")
    for p in pendentes:
        if p not in vistos:
            erros.append(f"item pendente sem bloco: {p}")
    return erros


class BlocosTest(unittest.TestCase):
    def test_a_estrutura_real_esta_correta(self):
        self.assertEqual(validar(BLOCOS, WORKFLOW, fila_helper.PENDENTES_ESPERADOS), [])

    def test_a_ordem_e_a_aprovada_em_30_11(self):
        self.assertEqual(BLOCOS["ordem_aprovada"], IDS_BLOCOS)  # 4, 3, 5; Ponte e Ciclo Real quando os atos dele chegarem

    def test_o_bloco_da_ponte_tem_o_gate_c8_e_a_entrega_do_ponte_prova(self):
        b = next(b for b in BLOCOS["blocos"] if b["id"] == "B1-PONTE")
        self.assertEqual(b["validacao"], next(i for i in WORKFLOW["work_queue"] if i["id"] == "PONTE-PROVA")["deliverable"])
        self.assertTrue(all(t in b["gate"][0] for t in ("EFETIVO", "EFICAZ", "EFICIENTE", "C8")))

    def test_gates_sao_propostas_por_evidencia_sem_limiar_numerico_inventado(self):
        for b in BLOCOS["blocos"]:
            for g in b["gate"]:
                if b["id"] == "B1-PONTE":
                    continue  # o C8 cita n>=20 e Wilson>=0,80 do G4 já aprovado (E66 e E59); limiares de eficiência dependem dele
                self.assertNotRegex(g, r"\b\d+\s?%|\bn\s?>=?\s?\d+", (b["id"], g))
        self.assertIn("PROPOSTAS", BLOCOS["natureza"])
        self.assertIn("nenhum limiar numerico foi inventado", BLOCOS["natureza"])

    def test_cada_item_pendente_esta_em_exatamente_um_bloco(self):
        em = [i for b in BLOCOS["blocos"] for i in b["itens"]]
        self.assertTrue(set(fila_helper.PENDENTES_ESPERADOS) <= set(em), sorted(set(fila_helper.PENDENTES_ESPERADOS) - set(em)))  # todo pendente tem bloco; o bloco guarda também os itens já entregues
        self.assertEqual(len(em), len(set(em)))

    def test_next_task_projeta_os_blocos_e_o_foco_e_o_bloco_4(self):
        fila = fila_helper.fila_real()
        d = next_task.compute(ROOT)["blocos"]
        self.assertEqual(d["bloco_em_foco"], "B1-PONTE")  # decisão dele de 01/12/2026: a ponte é a prioridade (antes: B5); B6 só tem itens planejados  # B6 só tem itens planejados (AUD-01 ainda fora do WORKFLOW por falta de folga): o foco dos itens da fila segue no B5; o `proximo_planejado` aponta o AUD-01  # os blocos 4 (E88) e 3 (E87) estão validados; o bloco 5 está executado (PP-10, E71) mas não validado (G5.2) e ganhou PEND-01, PEND-05 e PEND-08 (30/11): o foco fica nele
        self.assertEqual(d["itens_sem_bloco"], [])
        self.assertEqual([b["id"] for b in d["blocos"]], IDS_BLOCOS)
        self.assertEqual([b["validado"] for b in d["blocos"]], [True, True, True, False, True, True, False, False, True, False, False, False, False])  # B9A a B9C (validado em E121, 05/12/2026) e B9E vêm primeiro (05/12/2026), B9D depois da Ponte; B9A e B9B validados (E119 e E120, 04/12/2026); os blocos 4 e 3 têm a entrega de validação (E88, E87)
        self.assertEqual(d["blocos"][4]["livres"], [])  # os 4 itens do bloco 4 estão entregues (E90, E74, E77, E76)
        self.assertEqual(fila_helper.id_do_proximo(fila), fila_helper.PROXIMO_ESPERADO)

    def test_item_esperando_dependencia_nao_e_livre(self):  # RT (entregue em 06/12/2026) saiu da lista; PP-08 e PP-09 esperam dependência: não são "livres" só por não terem bloqueio declarado
        b2 = next(b for b in next_task.compute(ROOT)["blocos"]["blocos"] if b["id"] == "B2-CICLO-REAL")
        for esperando in ("PP-08", "PP-09"):
            self.assertIn(esperando, b2["esperando_dependencia"])
            self.assertNotIn(esperando, b2["livres"])

    # contraprovas da validação pura
    def test_item_pendente_sem_bloco_reprova(self):
        b = copy.deepcopy(BLOCOS)
        next(x for x in b["blocos"] if "PP-12" in x["itens"])["itens"].remove("PP-12")
        self.assertTrue(any("sem bloco: PP-12" in e for e in validar(b, WORKFLOW, fila_helper.PENDENTES_ESPERADOS)))

    def test_item_em_dois_blocos_reprova(self):
        b = copy.deepcopy(BLOCOS)
        b["blocos"][1]["itens"].append("PP-16")
        self.assertTrue(any("dois blocos" in e for e in validar(b, WORKFLOW, fila_helper.PENDENTES_ESPERADOS)))

    def test_item_inexistente_na_fila_reprova(self):
        b = copy.deepcopy(BLOCOS)
        b["blocos"][0]["itens"].append("PP-99")
        self.assertTrue(any("PP-99 não existe" in e for e in validar(b, WORKFLOW, fila_helper.PENDENTES_ESPERADOS)))

    def test_bloco_sem_gate_ou_sem_validacao_ou_ordem_trocada_reprova(self):
        b = copy.deepcopy(BLOCOS)
        b["blocos"][2]["gate"] = []
        self.assertTrue(any("sem gate" in e for e in validar(b, WORKFLOW, fila_helper.PENDENTES_ESPERADOS)))
        b = copy.deepcopy(BLOCOS)
        b["blocos"][0]["validacao"] = "docs/governanca/qualquer.md"
        self.assertTrue(any("fora do padrão" in e for e in validar(b, WORKFLOW, fila_helper.PENDENTES_ESPERADOS)))
        b = copy.deepcopy(BLOCOS)
        b["blocos"][0]["ordem"], b["blocos"][1]["ordem"] = 2, 1
        self.assertTrue(any("ordem" in e for e in validar(b, WORKFLOW, fila_helper.PENDENTES_ESPERADOS)))

    def test_bloco_so_e_validado_com_a_entrega(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            raiz = Path(d)
            (raiz / "state").mkdir()
            (raiz / "state/BLOCOS.json").write_text(json.dumps(BLOCOS), encoding="utf-8")
            fila = {"feitos": [], "pendentes": ["PP-16"], "bloqueados": []}
            self.assertFalse(next_task.blocos_status(raiz, fila, WORKFLOW)["blocos"][0]["validado"])
            alvo = raiz / BLOCOS["blocos"][0]["validacao"]
            alvo.parent.mkdir(parents=True)
            alvo.write_text("x", encoding="utf-8")
            self.assertTrue(next_task.blocos_status(raiz, fila, WORKFLOW)["blocos"][0]["validado"])

    def test_arquivo_de_blocos_ausente_ou_ilegivel_nao_quebra_o_start(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(next_task.blocos_status(Path(d), {}, WORKFLOW), {})
            (Path(d) / "state").mkdir()
            (Path(d) / "state/BLOCOS.json").write_text("{quebrado", encoding="utf-8")
            self.assertEqual(next_task.blocos_status(Path(d), {}, WORKFLOW), {})


if __name__ == "__main__":
    unittest.main()
