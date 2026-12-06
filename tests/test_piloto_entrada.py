"""RT (piloto): construtor offline das entradas do piloto. Dados SINTÉTICOS; nenhum número real."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import piloto_entrada as pe  # noqa: E402
import promotion_gate as pg  # noqa: E402

DADOS = {"agora": "2026-12-10T10:00:00-04:00", "caderno_id": "SINT-1", "topic_ids": ["GER-LEG"], "convencao": "answered_excludes_unanswered",
         "respondidas": 18, "nao_respondidas": 2, "acertos": 12, "erros": 6,
         "resultado_por_topico": [{"topic_id": "GER-LEG", "attempted": 18, "correct": 12}], "tentativa_em": "2026-12-10T09:30:00-04:00"}


def com(**mut):
    d = copy.deepcopy(DADOS)
    d.update(mut)
    return d


class Entradas(unittest.TestCase):
    def test_recomendacao_e_resultado_validos_e_sem_marca_sintetica(self):
        for f in (pe.recomendacao, pe.resultado):
            nome, bruto, caminho = f(DADOS)
            entrada = json.loads(bruto)
            self.assertNotIn(pg.SYNTHETIC_KEY, entrada)
            self.assertEqual(entrada["origem"]["escritor"], "zapia")
            self.assertTrue(caminho.startswith("eventos/2026-12/"))
            self.assertTrue(nome.startswith("piloto-"))

    def test_resultado_liga_a_recomendacao_e_confere_os_totais(self):
        ev = json.loads(pe.resultado(DADOS)[1])["evento"]
        self.assertEqual(ev["recommendation_id"], json.loads(pe.recomendacao(DADOS)[1])["evento"]["recommendation_id"])
        self.assertEqual((ev["total"], ev["acertos"], ev["erros"], ev["nao_respondidas"]), (20, 12, 6, 2))

    def test_deterministico(self):
        self.assertEqual(pe.resultado(DADOS), pe.resultado(DADOS))

    def test_contraprovas_de_numeros_e_convencao(self):
        for ruim in (com(acertos=13), com(erros=5), com(convencao="outra"), com(convencao=None), com(respondidas=-1),
                     com(resultado_por_topico=[{"topic_id": "GER-LEG", "attempted": 18, "correct": 19}]),
                     com(resultado_por_topico=[{"topic_id": "TOPICO-INEXISTENTE", "attempted": 1, "correct": 1}]),
                     com(topic_ids=["GER-PORT"]),  # tópico do resultado fora da recomendação
                     com(tentativa_em="2026-12-11T09:30:00-04:00")):  # tentativa depois do registro
            with self.assertRaises((pe.DadosInvalidos, pg.Recusa)):
                pe.resultado(ruim)

    def test_contraprova_de_forma_dos_dados(self):
        for ruim in ({**DADOS, "extra": 1}, {k: v for k, v in DADOS.items() if k != "acertos"}, com(agora="ontem"), com(agora="2026-12-10T10:00:00"), com(caderno_id="  ")):
            with self.assertRaises(pe.DadosInvalidos):
                pe.resultado(ruim)

    def test_caderno_em_branco_na_recomendacao(self):
        with self.assertRaises(pe.DadosInvalidos):
            pe.recomendacao(com(caderno_id="  "))
        with self.assertRaises(pe.DadosInvalidos):
            pe.recomendacao(com(caderno_id=7))

    def test_contraprova_de_dado_pessoal_no_texto(self):
        with self.assertRaises((pe.DadosInvalidos, pg.Recusa)):
            pe.recomendacao(com(caderno_id="fulano@example.com"))
        with self.assertRaises((pe.DadosInvalidos, pg.Recusa)):
            pe.recomendacao(com(caderno_id="ghp_" + "a" * 36))


class Cli(unittest.TestCase):
    def roda(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts/piloto_entrada.py"), *args], capture_output=True, text=True)

    def test_grava_fora_do_repo_e_nao_imprime_numeros(self):
        with tempfile.TemporaryDirectory() as t:
            d, s = Path(t) / "d.json", Path(t) / "s.json"
            d.write_text(json.dumps(DADOS), encoding="utf-8")
            r = self.roda("resultado", "--dados", str(d), "--saida", str(s))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(s.is_file())
            for n in ("12", "18"):
                self.assertNotIn('"acertos"', r.stdout)
            self.assertIn("EVENTO=eventos/2026-12/", r.stdout)

    def test_recusa_caminho_dentro_do_repositorio(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "d.json"
            d.write_text(json.dumps(DADOS), encoding="utf-8")
            r = self.roda("resultado", "--dados", str(d), "--saida", str(ROOT / "scripts" / "nao_gravar.json"))
            self.assertEqual(r.returncode, 1)
            self.assertFalse((ROOT / "scripts" / "nao_gravar.json").exists())
            r2 = self.roda("resultado", "--dados", str(ROOT / "config" / "topics.csv"), "--saida", str(Path(t) / "s.json"))
            self.assertEqual(r2.returncode, 1)

    def test_erro_nao_ecoa_o_conteudo(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "d.json"
            d.write_text(json.dumps(com(acertos=999)), encoding="utf-8")
            r = self.roda("resultado", "--dados", str(d), "--saida", str(Path(t) / "s.json"))
            self.assertEqual(r.returncode, 1)
            self.assertNotIn("999", r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
