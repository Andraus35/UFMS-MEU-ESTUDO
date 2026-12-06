"""RV-01: grade de datas do plano de revisão até a prova. Offline; sem dado pessoal."""
import json
import subprocess
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import plano_revisao_prova as p  # noqa: E402

INI = date(2026, 12, 7)


class Plano(unittest.TestCase):
    def test_cobre_todos_os_topicos_do_cargo(self):
        for c in ("523", "324"):
            ids = p.topicos(c)
            self.assertEqual(p.resumo(p.plano(c, INI), ids)["topicos_sem_estudo_novo"], [])

    def test_cargos_nao_se_misturam(self):
        self.assertFalse(any(t.startswith("324-") for t in p.topicos("523")))
        self.assertFalse(any(t.startswith("523-") for t in p.topicos("324")))

    def test_sem_topico_novo_nos_dias_finais(self):
        for l in p.plano("523", INI):
            if l["fase"] in ("DIAS_FINAIS", "PROVA"):
                self.assertIsNone(l["novo"])

    def test_lista_longa_nao_invade_dias_finais(self):
        ids = ["T%02d" % i for i in range(60)]
        d = p.plano("523", INI, ids=ids)
        novos = [l["data"] for l in d if l["novo"]]
        self.assertEqual(max(novos), (p.PROVA_PADRAO - timedelta(days=p.DIAS_FINAIS + 1)).isoformat())

    def test_revisao_nunca_apos_nem_no_dia_da_prova(self):
        for l in p.plano("523", INI):
            if l["fase"] == "PROVA":
                self.assertEqual(l["revisoes"], [])
            self.assertLessEqual(l["data"], p.PROVA_PADRAO.isoformat())

    def test_intervalos_7_15_30_no_primeiro_estudo(self):
        d = p.plano("523", INI)
        por = {l["data"]: l for l in d}
        d0 = INI  # GER-PORT é o primeiro
        for k in (7, 15, 30):
            r = por[(d0 + timedelta(days=k)).isoformat()]["revisoes"]
            self.assertIn({"topico": "GER-PORT", "intervalo_dias": k}, r)

    def test_tres_revisoes_por_topico(self):
        d = p.plano("324", INI)
        self.assertEqual(p.resumo(d, p.topicos("324"))["revisoes"], 3 * len(p.topicos("324")))

    def test_primeiro_estudo_antes_da_prova(self):
        for l in p.plano("523", INI):
            if l["novo"]:
                self.assertLess(l["data"], (p.PROVA_PADRAO - timedelta(days=p.DIAS_FINAIS)).isoformat())

    def test_rejeita_entradas_invalidas(self):
        with self.assertRaises(ValueError):
            p.topicos("999")
        with self.assertRaises(ValueError):
            p.plano("523", p.PROVA_PADRAO)
        with self.assertRaises(ValueError):
            p.plano("523", date(2027, 2, 1))

    def test_inicio_tardio_deixa_topico_sem_estudo_e_acusa(self):
        r = p.resumo(p.plano("523", date(2027, 1, 5)), p.topicos("523"))
        self.assertTrue(r["topicos_sem_estudo_novo"])

    def test_deterministico_e_cli(self):
        a = subprocess.run([sys.executable, str(ROOT / "scripts/plano_revisao_prova.py"), "--cargo", "523", "--inicio", "2026-12-07"], capture_output=True, text=True)
        b = subprocess.run([sys.executable, str(ROOT / "scripts/plano_revisao_prova.py"), "--cargo", "523", "--inicio", "2026-12-07"], capture_output=True, text=True)
        self.assertEqual(a.returncode, 0)
        self.assertEqual(a.stdout, b.stdout)
        self.assertEqual(json.loads(a.stdout)["resumo"]["dias"], 42)

    def test_texto_uma_linha_por_dia_com_titulos(self):
        d = p.plano("523", INI)
        t = p.texto(d, p.titulos()).splitlines()
        self.assertEqual(len(t), len(d))
        self.assertIn("NOVO: GER-PORT (Língua Portuguesa)", t[0])
        self.assertIn("PROVA", t[-1])
        self.assertNotIn("NOVO", t[-1])
        self.assertIn("REVISAR: GER-PORT D+7", t[7])

    def test_sem_dado_pessoal_nem_quantidade_inventada(self):
        saida = json.dumps(p.plano("523", INI))
        for proibido in ("questoes", "questões", "nota", "acerto"):
            self.assertNotIn(proibido, saida)


if __name__ == "__main__":
    unittest.main()
