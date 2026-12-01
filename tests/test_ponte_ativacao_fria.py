"""PTE-07: contabilidade descritiva da hipótese de ativação fria. Dados SINTÉTICOS; o relatório não decide nem libera o G4."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ponte_ativacao_fria as f  # noqa: E402


def ex(rodada, prompt, eng, hora, estado="CONFERIDA", codigo=None, gates=()):
    return {"rodada": rodada, "prompt": prompt, "pedido_eng": eng, "em": hora, "estado": estado, "codigo_parada": codigo, "codigos_gates": list(gates), "codigos_finos": []}


def kit(rodada, base, dia, falha_primeira=False):
    p = ("fonte", "contraprova", "questao")
    return [ex(rodada, p[i], f"eng-{base + i}", f"2026-12-{dia:02d}T10:0{i * 3}:00Z",
               *(("PARADO", "SALVAR_FALHOU") if (i == 0 and falha_primeira) else ("CONFERIDA", None))) for i in range(3)]


class AtivacaoFriaTest(unittest.TestCase):
    def test_kits_de_tres_comandos_confundem_posicao_e_prompt_e_nao_concluem(self):
        r = f.relatorio(kit("n1h", 9001, 1) + kit("n1i", 9004, 2, True))
        self.assertTrue(r["posicao_e_prompt_confundidos"])
        self.assertFalse(r["testavel"])
        self.assertTrue(any("NÃO é testável" in a for a in r["avisos"]))
        self.assertEqual(r["por_posicao"]["1"], {"n": 2, "falhas": 1})
        self.assertEqual(r["por_prompt"]["fonte"], {"n": 2, "falhas": 1})

    def test_isolada_de_outro_prompt_na_posicao_1_separa_posicao_de_prompt(self):
        isoladas = [ex(f"n1{c}", "questao", f"eng-{9010 + k}", f"2026-12-0{3 + k}T10:00:00Z") for k, c in enumerate("klm")]
        r = f.relatorio(kit("n1h", 9001, 1) + isoladas)
        self.assertFalse(r["posicao_e_prompt_confundidos"])
        self.assertTrue(r["testavel"])
        self.assertEqual(r["por_rodada_isolada"]["True"], {"n": 3, "falhas": 0})
        self.assertEqual(r["por_rodada_isolada"]["False"], {"n": 3, "falhas": 0})

    def test_repetir_so_a_fonte_isolada_nao_separa_e_o_aviso_diz_o_que_fazer(self):
        isoladas = [ex(f"n1{c}", "fonte", f"eng-{9010 + k}", f"2026-12-0{3 + k}T10:00:00Z") for k, c in enumerate("klm")]
        r = f.relatorio(kit("n1h", 9001, 1) + isoladas)
        self.assertTrue(r["posicao_e_prompt_confundidos"])
        self.assertTrue(any("outro prompt na posição 1" in a for a in r["avisos"]))

    def test_posicao_vem_da_ordem_dos_ids_e_nao_do_horario(self):
        inverso = [ex("n1x", "questao", "eng-9003", "2026-12-01T10:00:00Z"), ex("n1x", "fonte", "eng-9001", "2026-12-01T10:05:00Z")]
        pos = {e["prompt"]: e["posicao"] for e in f.enriquecer(inverso)}
        self.assertEqual(pos, {"fonte": 1, "questao": 2})

    def test_intervalo_desde_a_execucao_anterior_e_corte_na_mediana_observada(self):
        itens = [ex(f"n1{c}", "fonte", f"eng-{9020 + k}", h) for k, (c, h) in enumerate(zip("klmn", ("2026-12-01T10:00:00Z", "2026-12-01T10:01:00Z", "2026-12-01T10:11:00Z", "2026-12-01T12:11:00Z")))]
        e = f.enriquecer(itens)
        self.assertEqual([x["intervalo_s"] for x in e], [None, 60, 600, 7200])
        r = f.relatorio(itens)
        self.assertEqual(r["por_intervalo"]["corte_mediana_s"], 600)

    def test_codigos_ambiente_e_conteudo_sao_contados_separados_e_o_n_pequeno_avisa(self):
        itens = kit("n1h", 9001, 1) + [ex("n1i", "fonte", "eng-9004", "2026-12-02T10:00:00Z", "RECUSADA")]
        itens[0] = ex("n1h", "fonte", "eng-9001", "2026-12-01T10:00:00Z", "PARADO", "CONTA_ERRADA")
        r = f.relatorio(itens)
        self.assertEqual(r["por_codigo"], {"AMBIENTE:CONTA_ERRADA": 1, "CONTEUDO": 1, "OK": 2})
        self.assertTrue(any("descritiva" in a for a in r["avisos"]))

    def test_historico_vazio_nao_quebra_e_nao_afirma_nada(self):
        r = f.relatorio([])
        self.assertEqual(r["n"], 0)
        self.assertIsNone(r["por_intervalo"])
        self.assertTrue(any("autorrelato" in a for a in r["avisos"]))

    def test_item_sem_horario_nao_quebra_o_intervalo(self):
        itens = kit("n1h", 9001, 1)
        itens[1]["em"] = None
        r = f.relatorio(itens)
        self.assertEqual(r["n"], 3)

    def test_relatorio_nao_traz_limiar_de_decisao_nem_libera_o_g4(self):
        r = f.relatorio(kit("n1h", 9001, 1))
        self.assertNotIn("liberar", str(r).lower())
        self.assertNotIn("aprovado", str(r).lower())


if __name__ == "__main__":
    unittest.main()
