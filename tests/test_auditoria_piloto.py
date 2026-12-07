"""Auditoria planejado x ligado do piloto: gate, contraprovas e documentos gerados."""
import copy
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import auditoria_piloto as ap  # noqa: E402

DADOS = ap.carregar()
FILA = ap.ids_da_fila()
PENDENTES = ap.pendentes_pil()


def conferir(d, fila=None, pendentes=None):
    return ap.conferir(d, ROOT, FILA if fila is None else fila, PENDENTES if pendentes is None else pendentes)


def com(item_id, **mut):
    d = copy.deepcopy(DADOS)
    for i in d["itens"]:
        if i["id"] == item_id:
            i.update(mut)
    return d


class Gate(unittest.TestCase):
    def test_estado_real_do_repositorio_passa(self):
        self.assertEqual(conferir(DADOS), [])
        r = subprocess.run([sys.executable, str(ROOT / "scripts/auditoria_piloto.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_todos_os_componentes_pedidos_estao_cobertos(self):
        self.assertEqual({i["componente"] for i in DADOS["itens"]}, {"pipeline", "tutor", "zapia", "coach", "gemini", "tecconcursos"})
        ids = {i["id"] for i in DADOS["itens"]}
        for exigido in ("COA-02", "COA-03", "GEM-01", "TEC-01", "TEC-02", "TUT-04"):  # motivacao, adversarial, Gemini, TEC, E3
            self.assertIn(exigido, ids)

    def test_nada_e_provado_real_sem_leitura_de_volta_independente(self):
        self.assertFalse([i["id"] for i in DADOS["itens"] if i["estado"] == "PROVADO_REAL"])  # a auditoria nao infla o estado

    def test_contraprova_estado_incoerente(self):
        self.assertTrue(conferir(com("COA-04", codigo=["scripts/gates_mot.py"])))  # DOCUMENTADO com codigo
        self.assertTrue(conferir(com("COA-03", estado="DOCUMENTADO")))  # tem codigo: nao pode voltar a DOCUMENTADO
        self.assertTrue(conferir(com("COA-03", testes=[])))  # CODIGO_OFFLINE sem teste
        self.assertTrue(conferir(com("PIPE-02", prova_real="docs/governanca/E7_FECHAMENTO_JANELA_C6_20261118.md")))  # CODIGO_OFFLINE com prova real
        self.assertTrue(conferir(com("PIPE-02", testes=[])))  # CODIGO_OFFLINE sem teste
        self.assertTrue(conferir(com("TEC-01", prova_real=None)))  # PROVADO sem prova
        self.assertTrue(conferir(com("TEC-01", estado="INVENTADO")))

    def test_contraprova_caminho_inexistente_ou_fora_do_repo(self):
        self.assertTrue(conferir(com("PIPE-02", codigo=["scripts/nao_existe.py"])))
        self.assertTrue(conferir(com("PIPE-02", codigo=["../fora.py"])))
        self.assertTrue(conferir(com("PIPE-02", codigo=["/etc/passwd"])))
        self.assertTrue(conferir(com("PIPE-02", codigo=["scripts/../config/topics.csv"])))  # existe, mas com ..

    def test_contraprova_item_nao_provado_sem_tarefa_na_fila(self):
        self.assertTrue(conferir(com("COA-03", tarefa="PIL-99")))
        self.assertTrue(conferir(com("COA-03", tarefa="PP-01")))  # tarefa que nao e PIL
        self.assertTrue(conferir(DADOS, fila=[t for t in FILA if t != "PIL-07"]))

    def test_contraprova_tarefa_pendente_orfa_e_etapa_sem_item(self):
        self.assertTrue(conferir(DADOS, pendentes=PENDENTES + ["PIL-77"]))
        d = copy.deepcopy(DADOS); d["etapas_do_piloto"].append("F3")
        self.assertTrue(conferir(d))

    def test_contraprova_formato(self):
        d = copy.deepcopy(DADOS); d["itens"][0]["extra"] = 1
        self.assertTrue(conferir(d))
        d = copy.deepcopy(DADOS); d["itens"].append(copy.deepcopy(d["itens"][0]))
        self.assertTrue(conferir(d))
        self.assertTrue(conferir({"itens": []}))
        self.assertTrue(conferir(com("COA-03", limite="  ")))


class Documentos(unittest.TestCase):
    def test_e134_traz_a_tabela_gerada_atualizada(self):
        doc = (ROOT / "docs/governanca/E134_AUDITORIA_PLANEJADO_X_LIGADO.md").read_text(encoding="utf-8")
        trecho = doc.split("<!-- AUDITORIA:INICIO -->\n", 1)[1].split("<!-- AUDITORIA:FIM -->", 1)[0]
        self.assertEqual(trecho, ap.relatorio(DADOS))

    def test_e135_cita_as_tarefas_pendentes_as_etapas_e_nao_liga_nada(self):
        doc = (ROOT / "docs/governanca/E135_PLANO_DO_PILOTO.md").read_text(encoding="utf-8")
        for t in PENDENTES + ["PIL-00"]:
            self.assertIn(t, doc)
        for etapa in ("F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9"):
            self.assertRegex(doc, rf"\| {etapa} ")
        self.assertIn("`personal_results_writes_enabled` fica `false`", doc)
        for i in DADOS["itens"]:
            self.assertIn(i["id"], doc + (ROOT / "docs/governanca/E134_AUDITORIA_PLANEJADO_X_LIGADO.md").read_text(encoding="utf-8"))

    def test_fila_tem_as_tarefas_pil_com_entregavel_e_no_bloco_do_ciclo_real(self):
        w = json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))["work_queue"]
        pil = [i for i in w if i["id"].startswith("PIL-")]
        self.assertEqual([i["id"] for i in pil], ["PIL-00", "PIL-02", "PIL-03", "PIL-04", "PIL-05", "PIL-06", "PIL-07"])
        ids = {i["id"] for i in w}
        for i in pil:
            self.assertTrue(set(i["depends_on"]) <= ids, i["id"])
            self.assertRegex(i["deliverable"], r"^(docs/governanca/E\d+_[A-Z0-9_]+\.md|scripts/[a-z0-9_]+\.py)$")
        blocos = json.loads((ROOT / "state/BLOCOS.json").read_text(encoding="utf-8"))["blocos"]
        b2 = next(b for b in blocos if b["id"] == "B2-CICLO-REAL")
        self.assertTrue({i["id"] for i in pil} <= set(b2["itens"]))



if __name__ == "__main__":
    unittest.main()
