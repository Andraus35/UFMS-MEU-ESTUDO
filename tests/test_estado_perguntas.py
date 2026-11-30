"""PP-17 (E77): hook e script gravam e leem o MESMO estado em memory/PERGUNTAS.json (formato, leitura e comparação num módulo só)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import estado_perguntas as ep  # noqa: E402
import registrar_perguntas as rp  # noqa: E402
from test_hook_perguntas import HookRunner, bash, usuario  # noqa: E402


def stub(proj, ciclo=None, proximo="default", titulo="titulo um"):
    ciclo = {"tarefa": "RM-09", "pr": 240, "estado": "em_andamento"} if ciclo is None else ciclo
    fila = {"proximo": ({"id": "PP-16", "titulo": titulo} if proximo == "default" else proximo)}
    (proj / "scripts").mkdir(parents=True, exist_ok=True)
    (proj / "scripts" / "next_task.py").write_text(f"print({json.dumps(json.dumps({'ciclo': ciclo, 'fila': fila}))})\n", encoding="utf-8")
    return proj


class FormatoTests(unittest.TestCase):
    def test_montar_e_ler_dao_a_mesma_chave(self):
        t = ep.montar({"tarefa": "RM-09", "pr": 240, "estado": "em_andamento"}, {"id": "PP-16", "titulo": "Verificar proteções"})
        self.assertEqual(ep.ler(t), {"tarefa": "RM-09", "pr": "240", "estado": "em_andamento", "proximo": "PP-16"})

    def test_fila_vazia_nao_grava_none_none(self):  # A6 de 29/11/2026
        for proximo in (None, {}, {"id": None, "titulo": None}):
            t = ep.montar({"tarefa": "RM-09", "pr": 1, "estado": "e"}, proximo)
            self.assertNotIn("None", t)
            self.assertIn("nenhum item livre", t)
            self.assertIsNone(ep.ler(t)["proximo"])

    def test_ciclo_incompleto_nao_gera_estado(self):
        for ciclo in ({}, {"tarefa": "T", "pr": 1}, {"tarefa": "T", "estado": "e"}, {"tarefa": " ", "pr": 1, "estado": "e"}, {"pr": 1, "estado": "e", "tarefa": None}):
            self.assertEqual(ep.montar(ciclo, {"id": "X", "titulo": "t"}), "", ciclo)

    def test_texto_livre_ou_formato_antigo_nao_e_lido(self):  # contraprova: o que estava gravado antes do PP-17
        for ruim in ("Estado lido agora: ciclo ativo RM-09 / PR #234; head e0dc512; proximo item: PP-10", "qualquer coisa", "",
                     "Estado lido agora: ciclo da tarefa RM-09 (PR #1) em 'e'", None, 7):
            self.assertIsNone(ep.ler(ruim), ruim)
            self.assertFalse(ep.mesmo_estado(ruim, ruim))

    def test_comparacao_so_pela_chave(self):
        base = ep.montar({"tarefa": "T", "pr": 1, "estado": "e"}, {"id": "X", "titulo": "um"})
        self.assertTrue(ep.mesmo_estado(base, ep.montar({"tarefa": "T", "pr": 1, "estado": "e"}, {"id": "X", "titulo": "OUTRO título"})))
        for outro in ({"tarefa": "U", "pr": 1, "estado": "e"}, {"tarefa": "T", "pr": 2, "estado": "e"}, {"tarefa": "T", "pr": 1, "estado": "f"}):
            self.assertFalse(ep.mesmo_estado(base, ep.montar(outro, {"id": "X", "titulo": "um"})), outro)
        self.assertFalse(ep.mesmo_estado(base, ep.montar({"tarefa": "T", "pr": 1, "estado": "e"}, {"id": "Y", "titulo": "um"})))
        self.assertFalse(ep.mesmo_estado(base, ep.montar({"tarefa": "T", "pr": 1, "estado": "e"}, None)))

    def test_estado_da_fila_le_o_next_task_do_projeto_e_falha_vazio(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(ep.estado_da_fila(d), "")  # sem scripts/next_task.py
            self.assertEqual(ep.ler(ep.estado_da_fila(stub(Path(d))))["proximo"], "PP-16")


class RegistrarTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.raiz = stub(Path(self.tmp.name))

    def lido(self):
        return json.loads((self.raiz / "memory" / "PERGUNTAS.json").read_text(encoding="utf-8"))["entradas"]

    def test_grava_o_estado_real_com_a_chave(self):
        rp.registrar(self.raiz, ["Gates: aprovo (Recomendado)"])
        e = self.lido()[-1]
        self.assertEqual(e["chave"], {"tarefa": "RM-09", "pr": "240", "estado": "em_andamento", "proximo": "PP-16"})
        self.assertEqual(ep.ler(e["estado"]), e["chave"])

    def test_recusa_estado_escrito_a_mao_fora_do_formato(self):
        with self.assertRaises(ValueError):
            rp.registrar(self.raiz, ["ok"], estado="Estado lido agora: ciclo ativo RM-09 / PR #234; head e0dc512; proximo item: PP-10")
        self.assertFalse((self.raiz / "memory" / "PERGUNTAS.json").exists())

    def test_nao_grava_quando_nao_consegue_ler_o_estado_real(self):
        (self.raiz / "scripts" / "next_task.py").unlink()
        with self.assertRaises(ValueError):
            rp.registrar(self.raiz, ["ok"])
        self.assertFalse((self.raiz / "memory" / "PERGUNTAS.json").exists())

    def test_fila_vazia_grava_estado_legivel(self):
        stub(self.raiz, proximo=None)
        rp.registrar(self.raiz, ["ok"])
        self.assertIsNone(self.lido()[-1]["chave"]["proximo"])
        self.assertNotIn("None", self.lido()[-1]["estado"])


class HookELeituraTests(HookRunner, unittest.TestCase):
    """Ida e volta: o que o script grava é exatamente o que o hook compara."""

    def setUp(self):
        super().setUp()
        self.proj = stub(self.dir / "proj")

    def registrar(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/registrar_perguntas.py"), "--root", str(self.proj), "--resposta", "pergunta: resposta"],
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)

    def hook(self):
        return self.rodar([usuario(), bash("git push")], projeto=self.proj)

    def test_depois_de_registrar_o_hook_nao_repete_a_pergunta(self):
        self.assertBloqueia(self.hook())  # sem registro: pergunta
        self.registrar()
        self.assertIsNone(self.hook())  # com o registro do script: o mesmo estado, não repete

    def test_mudou_o_proximo_item_bloqueia_e_mostra_o_que_mudou(self):  # contraprova
        self.registrar()
        stub(self.proj, proximo={"id": "PP-99", "titulo": "outro"})
        motivo = self.assertBloqueia(self.hook())
        self.assertIn("O que mudou desde a última pergunta:", motivo)
        self.assertIn("PP-16", motivo)
        self.assertIn("PP-99", motivo)

    def test_mudou_o_pr_ou_a_situacao_bloqueia(self):
        self.registrar()
        stub(self.proj, ciclo={"tarefa": "RM-09", "pr": 241, "estado": "em_andamento"})
        self.assertBloqueia(self.hook())
        stub(self.proj, ciclo={"tarefa": "RM-09", "pr": 240, "estado": "pronto"})
        self.assertBloqueia(self.hook())

    def test_so_o_titulo_mudou_nao_repete(self):  # antes do PP-17 o texto inteiro era comparado
        self.registrar()
        stub(self.proj, titulo="titulo reescrito depois")
        self.assertIsNone(self.hook())

    def test_fila_vazia_registrada_nao_repete(self):  # A6
        stub(self.proj, proximo=None)
        self.registrar()
        self.assertIsNone(self.hook())

    def test_entrada_legada_em_texto_livre_pergunta_como_antes(self):  # contraprova: as entradas antigas do PERGUNTAS.json
        (self.proj / "memory").mkdir()
        legado = "Estado lido agora: ciclo ativo RM-09 / PR #240; proximo item: PP-16"
        (self.proj / "memory" / "PERGUNTAS.json").write_text(json.dumps({"versao": 1, "entradas": [{"estado": legado, "respostas": ["a: b"]}]}), encoding="utf-8")
        self.assertBloqueia(self.hook())

    def test_hook_e_script_usam_o_mesmo_modulo(self):
        hook = (ROOT / ".claude/hooks/perguntas_boas_praticas.py").read_text(encoding="utf-8")
        script = (ROOT / "scripts/registrar_perguntas.py").read_text(encoding="utf-8")
        for fonte in (hook, script):
            self.assertIn("import estado_perguntas as", fonte)
        self.assertNotIn("próximo item da fila: %s", hook)  # o hook não monta mais a string por conta própria
        self.assertNotIn("próximo item da fila: %s", script)


class RepositorioRealTests(unittest.TestCase):
    def test_a_ultima_entrada_do_perguntas_json_real_e_legivel_pelo_hook(self):
        d = json.loads((ROOT / "memory/PERGUNTAS.json").read_text(encoding="utf-8"))
        ultima = d["entradas"][-1]
        self.assertIsNotNone(ep.ler(ultima["estado"]), ultima["estado"])
        self.assertEqual(ultima["chave"], ep.ler(ultima["estado"]))
        self.assertNotIn("None", ultima["estado"])

    def test_o_estado_real_do_repositorio_e_legivel(self):
        self.assertIsNotNone(ep.ler(ep.estado_da_fila(ROOT)))


if __name__ == "__main__":
    unittest.main()
