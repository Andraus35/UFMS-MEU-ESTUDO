import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import next_task  # noqa: E402

QUEUE = [
    {"id": "S1", "title": "um", "roadmap_task": "RM-08", "deliverable": "docs/especificacoes/S1_a.md",
     "depends_on": [], "blocking_inputs": [], "optional_inputs": []},
    {"id": "S2", "title": "dois", "roadmap_task": "RM-08", "deliverable": "docs/especificacoes/S2_b.md",
     "depends_on": ["S1"], "blocking_inputs": [], "optional_inputs": ["x"]},
]


def git(root, *a):
    subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", *a],
                   check=True, capture_output=True)


class NextTaskTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)
        (self.root / "state").mkdir()
        (self.root / "docs/especificacoes").mkdir(parents=True)
        self.set_workflow(pr=5)

    def set_workflow(self, pr=5, queue=QUEUE):
        wf = {"active": {"task_id": "RM-08", "branch": "feat/x", "pr_number": pr}, "work_queue": queue}
        (self.root / "state/WORKFLOW.json").write_text(json.dumps(wf), encoding="utf-8")

    def init_git(self, *subjects):
        git(self.root, "init", "-q", "-b", "main")
        for n, subj in enumerate(subjects):
            (self.root / f"f{n}.txt").write_text(str(n))
            git(self.root, "add", "-A")
            git(self.root, "commit", "-q", "-m", subj)

    def test_pr_mesclado_detectado_pelo_historico(self):
        self.init_git("antes", "feat: coisa (#5)")
        c = next_task.compute(self.root)["ciclo"]
        self.assertEqual(c["estado"], "encerrado_recibo_pendente")
        self.assertEqual(len(c["merge_sha"]), 40)

    def test_numero_diferente_nao_conta_como_mesclado(self):
        self.init_git("feat: coisa (#50)", "feat: outra (#15)")
        self.assertEqual(next_task.compute(self.root)["ciclo"]["estado"], "em_andamento")

    def test_commit_de_branch_com_numero_no_assunto_nao_conta_como_squash(self):
        # Contraprova do falso positivo: "(#5)" num commit da branch de trabalho não é o squash em main.
        self.init_git("base")
        git(self.root, "checkout", "-q", "-b", "feat/x")
        (self.root / "g.txt").write_text("g")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "trabalho do lote (#5)")
        c = next_task.compute(self.root)["ciclo"]
        self.assertEqual(c["estado"], "em_andamento")
        self.assertNotIn("merge_sha", c)

    def test_squash_em_main_continua_detectado_estando_na_branch(self):
        self.init_git("base", "feat: coisa (#5)")
        git(self.root, "checkout", "-q", "-b", "feat/x")
        (self.root / "g.txt").write_text("g")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "mais trabalho")
        self.assertEqual(next_task.compute(self.root)["ciclo"]["estado"], "encerrado_recibo_pendente")

    def test_sem_git_fica_indeterminado(self):
        self.assertEqual(next_task.compute(self.root)["ciclo"]["estado"], "indeterminado")

    def test_sem_pr_registrado_e_andamento(self):
        self.set_workflow(pr=None)
        self.assertEqual(next_task.compute(self.root)["ciclo"]["estado"], "em_andamento")

    def test_proximo_item_respeita_entrega_e_dependencia(self):
        f = next_task.compute(self.root)["fila"]
        self.assertEqual(f["proximo"]["id"], "S1")
        (self.root / "docs/especificacoes/S1_a.md").write_text("x")
        f = next_task.compute(self.root)["fila"]
        self.assertEqual((f["feitos"], f["proximo"]["id"]), (["S1"], "S2"))
        self.assertEqual(f["proximo"]["insumos_que_melhoram"], ["x"])

    def test_dependencia_nao_atendida_nao_libera_item(self):
        (self.root / "docs/especificacoes/S2_b.md").write_text("x")  # S2 existe, S1 não
        f = next_task.compute(self.root)["fila"]
        self.assertEqual(f["proximo"]["id"], "S1")

    def test_item_de_codigo_pede_implementacao_e_item_de_especificacao_pede_pesquisa(self):
        self.assertIn("pesquisa obrigatória", next_task.compute(self.root)["fila"]["acao"])
        wf = json.loads((self.root / "state/WORKFLOW.json").read_text())
        wf["work_queue"] = [{"id": "C4", "title": "codigo", "roadmap_task": "RM-08", "deliverable": "scripts/command_box.py",
                             "depends_on": [], "blocking_inputs": [], "optional_inputs": []}]
        (self.root / "state/WORKFLOW.json").write_text(json.dumps(wf))
        acao = next_task.compute(self.root)["fila"]["acao"]
        self.assertIn("Implementar o item C4", acao)
        self.assertNotIn("pesquisa obrigatória", acao)

    def test_repositorio_real_ordena_c4_runner_hook_antes_de_s9(self):
        ids = [i["id"] for i in json.loads((ROOT / "state/WORKFLOW.json").read_text())["work_queue"]]
        self.assertLess(ids.index("S6"), ids.index("C4"))
        self.assertLess(ids.index("C4"), ids.index("RUNNER"))
        self.assertLess(ids.index("RUNNER"), ids.index("HOOK"))
        self.assertLess(ids.index("HOOK"), ids.index("COMANDOS"))
        self.assertLess(ids.index("COMANDOS"), ids.index("CODEOWNERS"))
        self.assertLess(ids.index("CODEOWNERS"), ids.index("C3"))
        self.assertLess(ids.index("C3"), ids.index("S9"))

    def test_item_com_insumo_bloqueante_nao_e_o_proximo_e_o_seguinte_liberado_assume(self):
        wf = json.loads((self.root / "state/WORKFLOW.json").read_text())
        wf["work_queue"] = [
            {"id": "S1", "title": "espera", "roadmap_task": "RM-08", "deliverable": "docs/especificacoes/S1_a.md",
             "depends_on": [], "blocking_inputs": ["resposta da Zapia"], "optional_inputs": []},
            {"id": "L1", "title": "codigo", "roadmap_task": "RM-08", "deliverable": "scripts/x.py",
             "depends_on": [], "blocking_inputs": [], "optional_inputs": []}]
        (self.root / "state/WORKFLOW.json").write_text(json.dumps(wf))
        f = next_task.compute(self.root)["fila"]
        self.assertEqual(f["proximo"]["id"], "L1")
        self.assertEqual(f["bloqueados"], [{"id": "S1", "aguarda": ["resposta da Zapia"]}])
        self.assertEqual(f["pendentes"], ["S1", "L1"])

    def test_so_ha_itens_bloqueados_pede_o_insumo_e_nao_manda_comecar(self):
        wf = json.loads((self.root / "state/WORKFLOW.json").read_text())
        wf["work_queue"] = [{"id": "S1", "title": "espera", "roadmap_task": "RM-08", "deliverable": "docs/especificacoes/S1_a.md",
                             "depends_on": [], "blocking_inputs": ["insumo"], "optional_inputs": []}]
        (self.root / "state/WORKFLOW.json").write_text(json.dumps(wf))
        f = next_task.compute(self.root)["fila"]
        self.assertIsNone(f["proximo"])
        self.assertIn("aguardam insumo do proprietário", f["acao"])
        self.assertNotIn("Executar o item", f["acao"])

    def test_insumo_entregue_libera_o_item(self):
        wf = json.loads((self.root / "state/WORKFLOW.json").read_text())
        wf["work_queue"][0]["blocking_inputs"] = ["algo"]  # S1 bloqueado; S2 depende de S1
        (self.root / "state/WORKFLOW.json").write_text(json.dumps(wf))
        f = next_task.compute(self.root)["fila"]
        self.assertIsNone(f["proximo"])
        self.assertEqual([b["id"] for b in f["bloqueados"]], ["S1"])
        wf["work_queue"][0]["blocking_inputs"] = []  # o insumo chegou
        (self.root / "state/WORKFLOW.json").write_text(json.dumps(wf))
        f = next_task.compute(self.root)["fila"]
        self.assertEqual((f["proximo"]["id"], f["bloqueados"]), ("S1", []))

    def test_fila_concluida(self):
        for i in QUEUE:
            (self.root / i["deliverable"]).write_text("x")
        f = next_task.compute(self.root)["fila"]
        self.assertIsNone(f["proximo"])
        self.assertIn("concluída", f["acao"])

    def test_repositorio_real_tem_proximo_item(self):
        r = next_task.compute(ROOT)
        self.assertIn(r["ciclo"]["estado"], {"em_andamento", "encerrado_recibo_pendente", "indeterminado"})
        self.assertTrue(r["fila"]["proximo"] is None or r["fila"]["proximo"]["procedimento"])


if __name__ == "__main__":
    unittest.main()
