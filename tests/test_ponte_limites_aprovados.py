"""PTE-02: limites e limiares da ponte aprovados pelo proprietário em 01/12/2026 (E111): o arquivo é válido para o decisor e não muda sem nova aprovação."""
import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ponte_amostra_guardas as g  # noqa: E402

LIM = json.loads((ROOT / "config/ponte_amostra_limites.json").read_text(encoding="utf-8"))
C8 = json.loads((ROOT / "config/ponte_limiares_c8.json").read_text(encoding="utf-8"))
AGORA = datetime(2026, 12, 2, 12, 0, tzinfo=timezone.utc)


class LimitesAprovadosTest(unittest.TestCase):
    def test_o_arquivo_e_valido_para_o_decisor(self):
        self.assertEqual(g.validar_limites(LIM), LIM)

    def test_valores_aprovados_em_01_12_2026_e_nao_mudam_sem_nova_aprovacao(self):
        self.assertEqual({k: v for k, v in LIM.items()}, {"n_alvo": 20, "n_maximo": 40, "max_tentativas_por_comando": 2, "max_paradas_ambiente_seguidas": 3,
                                                          "max_execucoes_por_dia": 12, "intervalo_minimo_segundos": 300, "contar_ambiente_no_n": True,
                                                          "aprovado_por": "proprietario", "aprovado_em": "2026-12-01"})
        self.assertEqual({k: C8[k] for k in ("tempo_por_comando_segundos_max", "taxa_paradas_ambiente_max", "atos_do_proprietario_por_rodada_max", "aprovado_por", "aprovado_em")},
                         {"tempo_por_comando_segundos_max": 300, "taxa_paradas_ambiente_max": 0.10, "atos_do_proprietario_por_rodada_max": 0, "aprovado_por": "proprietario", "aprovado_em": "2026-12-01"})

    def test_com_o_historico_real_das_tres_rodadas_o_decisor_manda_executar_a_fonte(self):
        from test_ponte_amostra_guardas import TaxaG4Test
        r = g.decidir(TaxaG4Test.REAL, LIM, AGORA)
        self.assertEqual((r["acao"], r["prompt"]), ("EXECUTAR", "fonte"))  # menor n e desempate pela ordem fixa

    def test_a_taxa_de_paradas_de_hoje_falha_o_limiar_proposto_e_isso_fica_visivel(self):
        from test_ponte_amostra_guardas import TaxaG4Test
        c = g.contabilizar(TaxaG4Test.REAL)
        paradas = sum(v["ambiente"] for v in c.values())
        total = sum(v["conferidas"] + v["conteudo"] + v["ambiente"] for v in c.values())
        self.assertEqual((paradas, total), (2, 9))
        self.assertGreater(paradas / total, C8["taxa_paradas_ambiente_max"])  # falha hoje (E111): o dado não foi ajustado para passar

    def test_limite_aprovado_por_outro_ou_sem_data_nao_vale(self):
        for k, v in (("aprovado_por", "agente"), ("aprovado_em", "2026-12-1")):
            m = dict(LIM); m[k] = v
            with self.assertRaises(g.LimitesInvalidos):
                g.validar_limites(m)


if __name__ == "__main__":
    unittest.main()
