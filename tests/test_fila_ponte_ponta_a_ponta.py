"""Fila PP-01 a PP-17 (29/11/2026): o que não ficou provado na ponte Tutor–Coach–Zapia–Notebook, na `work_queue` do WORKFLOW."""
import copy
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))
PP = [f"PP-{n:02d}" for n in range(1, 18)]
DELIVERABLE = re.compile(r"^(?:docs/governanca/E(?:6[2-9]|7[0-7])_[A-Z0-9_]+\.md|scripts/termux/[a-z0-9_]+\.sh)$")
DO_PROPRIETARIO = {"PP-01", "PP-05", "PP-06", "PP-07", "PP-08", "PP-09", "PP-12"}  # exigem ato ou decisão dele (PP-04 feito; PP-11 aprovado, mas sequenciado depois do Bloco 4; PP-14 e PP-17 aprovados e livres: PP-17 sai desta lista em 30/11/2026)
SO_DA_SESSAO = {"PP-02", "PP-03", "PP-11", "PP-13", "PP-14", "PP-15", "PP-16", "PP-17"}  # PP-16: a leitura não dependeu do acesso dele (E76)  # a sessão resolve sozinha (o PP-10 é da sessão, mas o proprietário o sequenciou depois dos Blocos 4 e 3)
FEITOS = {"PP-02", "PP-03", "PP-04", "PP-10", "PP-11", "PP-13", "PP-14", "PP-15", "PP-16", "PP-17"}  # entrega existe: E63 (hook v7), E64 (contraprova sem citacao), E74 (PP-14, e-mails), E77 (PP-17, estado das perguntas), E76 (PP-16, proteções), E71 (PP-10, adversariais) e scripts/termux/partes_hook.sh; ao fechar um item, acrescentar aqui


def validar(queue):
    """Devolve a lista de problemas da fila PP; vazia quando a estrutura está correta."""
    queue = [i for i in queue if not i["id"].startswith(("PEND-", "AUD-"))]  # itens de pendências (30/11/2026) vêm depois; ver FILA_PENDENCIAS_PRIORIDADE
    erros, ids = [], [i["id"] for i in queue]
    if ids[-len(PP):] != PP:
        erros.append("os 17 itens PP-01 a PP-17 precisam ser os últimos, em ordem")
    posicao = {id_: n for n, id_ in enumerate(ids)}
    entregas = [i["deliverable"] for i in queue]
    for item in queue:
        if not item["id"].startswith("PP-"):
            continue
        if not DELIVERABLE.match(item["deliverable"]):
            erros.append(f"{item['id']}: entrega fora do padrão (E62 a E77 ou scripts/termux)")
        if entregas.count(item["deliverable"]) != 1:
            erros.append(f"{item['id']}: entrega repetida na fila")
        for dep in item["depends_on"]:
            if dep not in posicao:
                erros.append(f"{item['id']}: dependência inexistente {dep}")
            elif posicao[dep] >= posicao[item["id"]]:
                erros.append(f"{item['id']}: dependência {dep} vem depois (ciclo ou ordem errada)")
        if item["id"] in DO_PROPRIETARIO and not item["blocking_inputs"]:
            erros.append(f"{item['id']}: depende de ato do proprietário e não declara o bloqueio")
        if item["id"] in SO_DA_SESSAO and item["blocking_inputs"]:
            erros.append(f"{item['id']}: a sessão resolve sozinha, não deveria declarar bloqueio do proprietário")
    return erros


class FilaPonteTests(unittest.TestCase):
    def test_a_fila_real_esta_correta(self):
        self.assertEqual(validar(WORKFLOW["work_queue"]), [])

    def test_o_primeiro_item_liberado_e_o_hook_v7(self):
        item = next(i for i in WORKFLOW["work_queue"] if i["id"] == "PP-02")
        self.assertEqual(item["depends_on"], ["N1-RODADA-5"])
        self.assertIn("lista Fontes", item["title"])

    def test_a_emissao_real_so_depende_do_que_foi_provado_antes(self):
        fila = {i["id"]: i for i in WORKFLOW["work_queue"]}
        self.assertEqual(fila["PP-09"]["roadmap_task"], "RM-08")
        self.assertEqual(set(fila["PP-09"]["depends_on"]), {"ZAPIA-LIGAR", "S22-PROVA-MIN", "PP-06", "PP-07"})
        self.assertEqual(fila["PP-04"]["depends_on"], ["PP-02", "PP-03"])
        self.assertEqual(fila["PP-08"]["depends_on"], ["PP-07"])

    def test_nenhuma_entrega_existe_antes_do_trabalho(self):
        for id_ in PP:  # a entrega só passa a existir quando o trabalho for feito; ao fechar um item, acrescentar a FEITOS
            item = next(i for i in WORKFLOW["work_queue"] if i["id"] == id_)
            if id_ in FEITOS:
                self.assertTrue((ROOT / item["deliverable"]).exists(), id_)
            elif (ROOT / item["deliverable"]).exists():
                self.fail(f"{id_}: entrega já existe; atualizar este teste ao fechar o item")

    def test_o_workflow_continua_no_limite_do_start(self):
        self.assertLess(len((ROOT / "state/WORKFLOW.json").read_bytes()), 64 * 1024)

    # contraprovas: a validação precisa rejeitar fila malformada
    def mutar(self, f):
        q = copy.deepcopy(WORKFLOW["work_queue"])
        f({i["id"]: i for i in q})
        return validar(q)

    def test_rejeita_dependencia_inexistente(self):
        self.assertTrue(self.mutar(lambda f: f["PP-03"].__setitem__("depends_on", ["PP-99"])))

    def test_rejeita_dependencia_que_vem_depois(self):
        self.assertTrue(self.mutar(lambda f: f["PP-02"].__setitem__("depends_on", ["PP-04"])))

    def test_rejeita_entrega_repetida(self):
        self.assertTrue(self.mutar(lambda f: f["PP-03"].__setitem__("deliverable", f["PP-02"]["deliverable"])))

    def test_rejeita_entrega_fora_do_padrao(self):
        self.assertTrue(self.mutar(lambda f: f["PP-10"].__setitem__("deliverable", "scripts/qualquer.py")))

    def test_rejeita_ato_do_proprietario_sem_bloqueio(self):
        self.assertTrue(self.mutar(lambda f: f["PP-07"].__setitem__("blocking_inputs", [])))

    def test_rejeita_item_da_sessao_com_bloqueio_indevido(self):
        self.assertTrue(self.mutar(lambda f: f["PP-02"].__setitem__("blocking_inputs", ["qualquer ato"])))

    def test_rejeita_item_removido_ou_fora_de_ordem(self):
        q = [i for i in copy.deepcopy(WORKFLOW["work_queue"]) if i["id"] != "PP-05"]
        self.assertTrue(validar(q))
        q = copy.deepcopy(WORKFLOW["work_queue"])
        ids = [i["id"] for i in q]
        a, b = ids.index("PP-16"), ids.index("PP-17")
        q[a], q[b] = q[b], q[a]
        self.assertTrue(validar(q))


if __name__ == "__main__":
    unittest.main()
