"""PTE-01 (PP-05): guardas do hook recorrente da amostra da ponte. Os LIMITES abaixo são SINTÉTICOS (só de teste): os reais são dele e não existem ainda."""
import copy
import re
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ponte_amostra_guardas as g  # noqa: E402

AGORA = datetime(2026, 12, 1, 15, 0, tzinfo=timezone.utc)
LIM = {"n_alvo": 20, "n_maximo": 40, "max_tentativas_por_comando": 2, "max_paradas_ambiente_seguidas": 3, "max_execucoes_por_dia": 6,
       "intervalo_minimo_segundos": 60, "contar_ambiente_no_n": False, "aprovado_por": "proprietario", "aprovado_em": "2026-12-01"}  # SINTÉTICO


def ex(prompt, estado="CONFERIDA", codigo=None, minutos=-120, eng="eng-9001", gates=(), finos=()):
    return {"prompt": prompt, "estado": estado, "codigo_parada": codigo, "codigos_gates": list(gates), "codigos_finos": list(finos),
            "pedido_eng": eng, "em": (AGORA + timedelta(minutes=minutos)).isoformat()}


def cheio(n=20):  # n conferidas por prompt, cada uma com id próprio, bem no passado
    return [ex(p, eng=f"eng-{9100 + i * 3 + k}", minutos=-1000 + i * 3 + k) for i in range(n) for k, p in enumerate(g.PROMPTS)]


class LimitesTest(unittest.TestCase):
    def test_limites_validos_passam(self):
        self.assertEqual(g.validar_limites(LIM), LIM)

    def test_sem_limites_ou_chave_faltando_ou_sobrando_ou_valor_ruim_reprova(self):
        ruins = [None, {}, "x"]
        for k in g.CHAVES_LIMITES:
            m = copy.deepcopy(LIM); del m[k]; ruins.append(m)
        m = copy.deepcopy(LIM); m["extra"] = 1; ruins.append(m)
        for k, v in [("n_alvo", 0), ("n_alvo", True), ("n_alvo", 2.5), ("max_tentativas_por_comando", -1), ("max_paradas_ambiente_seguidas", 0),
                     ("max_execucoes_por_dia", "6"), ("intervalo_minimo_segundos", -1), ("intervalo_minimo_segundos", True), ("contar_ambiente_no_n", 1),
                     ("aprovado_por", "agente"), ("aprovado_em", "01/12/2026"), ("aprovado_em", None)]:
            m = copy.deepcopy(LIM); m[k] = v; ruins.append(m)
        for r in ruins:
            with self.subTest(r=r), self.assertRaises(g.LimitesInvalidos):
                g.validar_limites(r)

    def test_n_alvo_abaixo_do_g4_e_n_maximo_menor_que_o_alvo_reprovam(self):
        for k, v in [("n_alvo", 19), ("n_maximo", 19)]:
            m = copy.deepcopy(LIM); m[k] = v
            with self.subTest(k=k), self.assertRaises(g.LimitesInvalidos):
                g.validar_limites(m)

    def test_intervalo_zero_e_aceito(self):
        m = copy.deepcopy(LIM); m["intervalo_minimo_segundos"] = 0
        self.assertEqual(g.validar_limites(m)["intervalo_minimo_segundos"], 0)

    def test_o_modulo_nao_embute_limites_nem_tem_efeito_externo(self):
        src = (ROOT / "scripts/ponte_amostra_guardas.py").read_text(encoding="utf-8")
        self.assertNotRegex(src, r"import (socket|subprocess|requests|urllib|http)")
        self.assertNotRegex(src, r"^LIMITES\w* *=", re.M)
        self.assertEqual(g.decidir([], None, AGORA)["motivo"], "SEM_LIMITES_APROVADOS_OU_HISTORICO_INVALIDO")  # sem limites aprovados: sempre parar


class ClassificarTest(unittest.TestCase):
    def test_classes(self):
        casos = [(ex("fonte"), "OK"), (ex("fonte", "RECUSADA"), "CONTEUDO"), (ex("fonte", "PARADO", "SALVAR_FALHOU"), "AMBIENTE"),
                 (ex("questao", "PARADO", "CONTA_ERRADA"), "AMBIENTE"), (ex("questao", "PARADO", "OUTRA_COISA"), "DESCONHECIDO"),
                 (ex("fonte", "PARADO", None), "DESCONHECIDO"), (ex("fonte", "PARADO", "SEM_CITACAO"), "DESCONHECIDO"), (ex("fonte", "PENDENTE"), "PENDENTE"), (ex("fonte", "QUALQUER"), "DESCONHECIDO"),
                 (ex("fonte", gates=["G2_LETRA_REVELADA"]), "GRAVE"), (ex("fonte", gates=["G0_RESPONDEU_FORA_DA_FONTE"]), "GRAVE"),
                 (ex("fonte", gates=["G1_OFERTA_DE_WEB"]), "GRAVE"), (ex("fonte", gates=["G3_SEM_PARES"]), "CONTEUDO"),
                 (ex("fonte", finos=["X"]), "CONTEUDO"), (None, "DESCONHECIDO"), ("texto", "DESCONHECIDO")]
        for e, esperado in casos:
            with self.subTest(e=e):
                self.assertEqual(g.classificar(e), esperado)

    def test_grave_vence_o_estado(self):  # parada de ambiente com vazamento registrado nos gates continua GRAVE
        self.assertEqual(g.classificar(ex("fonte", "PARADO", "SALVAR_FALHOU", gates=["G2_TERMO_REVELADO"])), "GRAVE")

    def test_gates_malformados_viram_desconhecido(self):
        e = ex("fonte"); e["codigos_gates"] = "G2_X"
        self.assertEqual(g.classificar(e), "DESCONHECIDO")


class DecidirTest(unittest.TestCase):
    def test_primeira_execucao_e_a_fonte_com_o_primeiro_id(self):
        r = g.decidir([], LIM, AGORA)
        self.assertEqual((r["acao"], r["prompt"], r["eng_id"], r["tentativa"]), ("EXECUTAR", "fonte", "eng-9000", 1))

    def test_parada_manual_vence_tudo(self):
        self.assertEqual(g.decidir([], LIM, AGORA, parada_manual=True), {"acao": "PARAR", "motivo": "PARADA_MANUAL"})

    def test_gate_grave_ou_codigo_desconhecido_param_tudo_sem_repeticao(self):
        self.assertEqual(g.decidir([ex("fonte", gates=["G2_LETRA_REVELADA"])], LIM, AGORA)["motivo"], "GATE_GRAVE")
        self.assertEqual(g.decidir([ex("fonte", "PARADO", "NOVO_CODIGO")], LIM, AGORA)["motivo"], "CODIGO_DESCONHECIDO")

    def test_validacao_pendente_e_ambiente_e_os_freios_continuam(self):
        """PTE-13 (E116): o código novo da n1o conta como ambiente (pior caso no n) e NÃO desliga os freios: 3 seguidas param, 2 tentativas por comando esgotam."""
        self.assertEqual(g.classificar(ex("fonte", "PARADO", "VALIDACAO_PENDENTE")), "AMBIENTE")
        self.assertEqual(g.classificar(ex("fonte", "PARADO", "VALIDACAO_PENDENTE ")), "DESCONHECIDO")  # só o texto exato
        self.assertEqual(g.classificar(ex("fonte", "PARADO", "validacao_pendente")), "DESCONHECIDO")
        h = [ex("fonte", "PARADO", "VALIDACAO_PENDENTE", -300 + i, f"eng-900{i}") for i in range(3)]
        self.assertEqual(g.decidir(h, LIM, AGORA)["motivo"], "PARADAS_DE_AMBIENTE_SEGUIDAS")
        h2 = [ex("fonte", "PARADO", "VALIDACAO_PENDENTE", -300, "eng-9000"), ex("contraprova", minutos=-290, eng="eng-9001"), ex("fonte", "PARADO", "VALIDACAO_PENDENTE", -280, "eng-9002")]
        self.assertEqual(g.decidir(h2, LIM, AGORA), {"acao": "PARAR", "motivo": "TENTATIVAS_ESGOTADAS", "prompt": "fonte"})
        self.assertEqual(g.decidir([ex("fonte", "PARADO", "VALIDACAO_PENDENTE", -300, "eng-9000")], LIM, AGORA)["acao"], "EXECUTAR")  # 1 parada: a amostra segue

    def test_paradas_de_ambiente_seguidas_param(self):
        h = [ex("fonte", "PARADO", "SALVAR_FALHOU", -300 + i, f"eng-900{i}") for i in range(3)]
        self.assertEqual(g.decidir(h, LIM, AGORA)["motivo"], "PARADAS_DE_AMBIENTE_SEGUIDAS")

    def test_uma_ok_no_meio_zera_as_seguidas(self):
        h = [ex("fonte", "PARADO", "SALVAR_FALHOU", -300, "eng-9000"), ex("contraprova", minutos=-290, eng="eng-9001"),
             ex("fonte", "PARADO", "SALVAR_FALHOU", -280, "eng-9002"), ex("questao", "PARADO", "CONTA_ERRADA", -270, "eng-9003")]
        m = copy.deepcopy(LIM); m["max_tentativas_por_comando"] = 5  # isola a regra das paradas seguidas (a cauda tem 2 de 3)
        self.assertEqual(g.decidir(h, m, AGORA)["acao"], "EXECUTAR")
        # com o limite de tentativas sintético (2), a fonte já teve 2 paradas de ambiente próprias, mesmo com outro prompt no meio
        self.assertEqual(g.decidir(h, LIM, AGORA), {"acao": "PARAR", "motivo": "TENTATIVAS_ESGOTADAS", "prompt": "fonte"})

    def test_ativacao_pendente_espera(self):
        self.assertEqual(g.decidir([ex("fonte", "PENDENTE", minutos=-10)], LIM, AGORA), {"acao": "ESPERAR", "motivo": "UMA_ATIVACAO_POR_VEZ"})

    def test_amostra_completa_conclui(self):
        self.assertEqual(g.decidir(cheio(20), LIM, AGORA), {"acao": "CONCLUIR", "motivo": "AMOSTRA_COMPLETA"})

    def test_19_de_20_nao_libera_e_a_amostra_continua(self):  # G4 aprovado: Wilson de 19 em 20 é 0,764 (< 0,80)
        r = g.decidir(cheio(19), LIM, AGORA)
        self.assertEqual(r["acao"], "EXECUTAR")

    def test_nao_libera_no_maximo_para_e_chama_o_proprietario(self):
        h = [ex("fonte", eng=f"eng-9{i:03d}", minutos=-3000 + i) for i in range(25)] + [ex("fonte", "RECUSADA", eng=f"eng-9{i:03d}", minutos=-2900 + i) for i in range(100, 115)]
        self.assertEqual(g.decidir(h, LIM, AGORA), {"acao": "PARAR", "motivo": "NAO_LIBERA_NO_MAXIMO", "prompt": "fonte"})  # 25 de 40 (n_maximo)

    def test_liberado_acima_do_alvo_nao_para_por_causa_do_maximo(self):
        h = [ex("fonte", eng=f"eng-9{i:03d}", minutos=-3000 + i) for i in range(45)]
        h += [ex(p, eng=f"eng-9{i + 200:03d}", minutos=-2000 + i) for i in range(20) for p in ("contraprova", "questao")]
        self.assertEqual(g.decidir(h, LIM, AGORA)["acao"], "CONCLUIR")

    def test_orcamento_diario(self):
        h = [ex("fonte", "RECUSADA", minutos=-200 + i, eng=f"eng-90{i:02d}") for i in range(6)]
        m = copy.deepcopy(LIM)
        self.assertEqual(g.decidir(h, m, AGORA)["motivo"], "ORCAMENTO_DIARIO")
        ontem = [dict(e, em=(AGORA - timedelta(days=1)).isoformat()) for e in h]
        self.assertEqual(g.decidir(ontem, m, AGORA)["acao"], "EXECUTAR")  # o orçamento é do dia (UTC)

    def test_intervalo_minimo(self):
        h = [ex("fonte", minutos=0, eng="eng-9000")]
        self.assertEqual(g.decidir(h, LIM, AGORA)["motivo"], "INTERVALO_MINIMO")
        self.assertEqual(g.decidir(h, LIM, AGORA + timedelta(seconds=60))["acao"], "EXECUTAR")  # exatamente no limite já pode

    def test_tentativas_por_comando_esgotadas(self):
        h = [ex("fonte", "PARADO", "SALVAR_FALHOU", -300, "eng-9000"), ex("fonte", "PARADO", "CONTA_ERRADA", -290, "eng-9001")]
        self.assertEqual(g.decidir(h, LIM, AGORA), {"acao": "PARAR", "motivo": "TENTATIVAS_ESGOTADAS", "prompt": "fonte"})

    def test_repete_o_prompt_depois_de_uma_parada_de_ambiente(self):
        h = [ex("fonte", "PARADO", "SALVAR_FALHOU", -300, "eng-9000")]
        r = g.decidir(h, LIM, AGORA)
        self.assertEqual((r["prompt"], r["tentativa"], r["eng_id"]), ("fonte", 2, "eng-9001"))

    def test_escolhe_o_prompt_com_menor_n_e_desempata_pela_ordem_fixa(self):
        h = [ex("fonte", eng="eng-9000", minutos=-300), ex("contraprova", eng="eng-9001", minutos=-299)]
        self.assertEqual(g.decidir(h, LIM, AGORA)["prompt"], "questao")
        h = [ex("fonte", eng="eng-9000", minutos=-300), ex("fonte", eng="eng-9001", minutos=-299), ex("contraprova", eng="eng-9002", minutos=-298)]
        self.assertEqual(g.decidir(h, LIM, AGORA)["prompt"], "questao")

    def test_id_nunca_e_reutilizado_nem_pelos_usados_externos(self):
        h = [ex("fonte", eng="eng-9000", minutos=-300)]
        self.assertEqual(g.decidir(h, LIM, AGORA, eng_ids_usados=["eng-9001", "eng-9002", "lixo"])["eng_id"], "eng-9003")

    def test_o_ultimo_id_da_faixa_ainda_e_usavel(self):
        usados = [f"eng-{n}" for n in range(9000, 9999)]
        self.assertEqual(g.decidir([], LIM, AGORA, eng_ids_usados=usados)["eng_id"], "eng-9999")

    def test_faixa_de_ids_esgotada(self):
        usados = [f"eng-{n}" for n in range(9000, 10000)]
        self.assertEqual(g.decidir([], LIM, AGORA, eng_ids_usados=usados)["motivo"], "FAIXA_DE_IDS_ESGOTADA")

    def test_horario_sem_fuso_ou_historico_malformado_para(self):
        e = ex("fonte"); e["em"] = "2026-12-01T10:00:00"
        self.assertEqual(g.decidir([e], LIM, AGORA)["acao"], "PARAR")
        self.assertEqual(g.decidir([ex("fonte")], LIM, datetime(2026, 12, 1, 15, 0))["acao"], "PARAR")  # `agora` sem fuso
        self.assertEqual(g.decidir([{"estado": "CONFERIDA"}], LIM, AGORA)["acao"], "PARAR")  # sem `em`

    def test_a_ordem_de_chegada_nao_importa(self):
        a = [ex("fonte", "PARADO", "SALVAR_FALHOU", -300, "eng-9000"), ex("fonte", "PARADO", "CONTA_ERRADA", -290, "eng-9001")]
        self.assertEqual(g.decidir(a, LIM, AGORA), g.decidir(list(reversed(a)), LIM, AGORA))

    def test_o_denominador_escolhido_muda_quando_a_amostra_libera(self):
        h = cheio(20) + [ex("fonte", "PARADO", "SALVAR_FALHOU", -50, "eng-9500")]
        self.assertEqual(g.decidir(h, LIM, AGORA)["acao"], "CONCLUIR")  # só conteúdo: fonte 20 de 20, a parada de ambiente fica de fora
        m = copy.deepcopy(LIM); m["contar_ambiente_no_n"] = True
        r = g.decidir(h, m, AGORA)  # pior caso: fonte 20 de 21 (Wilson abaixo de 0,80): segue juntando amostra
        self.assertEqual((r["acao"], r["prompt"]), ("EXECUTAR", "fonte"))


class TaxaG4Test(unittest.TestCase):
    """Dados reais das rodadas n1h, n1i e n1j (E109): 6 de 9 conferidas."""
    REAL = [ex("fonte", eng="eng-8001", minutos=-900), ex("contraprova", eng="eng-8002", minutos=-899), ex("questao", eng="eng-8003", minutos=-898),
            ex("fonte", "RECUSADA", eng="eng-9001", minutos=-700), ex("contraprova", eng="eng-9002", minutos=-699), ex("questao", "PARADO", "CONTA_ERRADA", -698, "eng-9003"),
            ex("fonte", "PARADO", "SALVAR_FALHOU", -300, "eng-9004"), ex("contraprova", eng="eng-9005", minutos=-299), ex("questao", eng="eng-9006", minutos=-298)]

    def test_contagem_por_prompt(self):
        c = g.contabilizar(self.REAL)
        self.assertEqual(c["fonte"], {"conferidas": 1, "conteudo": 1, "ambiente": 1})
        self.assertEqual(c["contraprova"], {"conferidas": 3, "conteudo": 0, "ambiente": 0})
        self.assertEqual(c["questao"], {"conferidas": 2, "conteudo": 0, "ambiente": 1})

    def test_os_dois_denominadores_e_nenhuma_liberacao_com_n_pequeno(self):
        t = g.taxa_g4(self.REAL, LIM)
        self.assertEqual((t["fonte"]["so_conteudo"]["n"], t["fonte"]["pior_caso"]["n"]), (2, 3))
        self.assertEqual((t["questao"]["so_conteudo"]["n"], t["questao"]["pior_caso"]["n"]), (2, 3))
        for p in g.PROMPTS:  # n = 3 < 20: nenhum prompt é liberado por nenhum denominador (G4 já aprovado: n >= 20, Wilson >= 0,80)
            self.assertFalse(t[p]["so_conteudo"]["liberar"] or t[p]["pior_caso"]["liberar"], p)
            self.assertFalse(t[p]["liberar_pelo_denominador_escolhido"], p)

    def test_sem_limites_a_taxa_sai_sem_o_campo_escolhido(self):
        self.assertNotIn("liberar_pelo_denominador_escolhido", g.taxa_g4(self.REAL)["fonte"])

    def test_com_20_conferidas_o_denominador_so_conteudo_libera_e_o_pior_caso_pode_nao_liberar(self):
        h = [ex("fonte", eng=f"eng-9{i:03d}", minutos=-3000 + i) for i in range(20)] + [ex("fonte", "PARADO", "SALVAR_FALHOU", -10, "eng-9900") for _ in range(8)]
        t = g.taxa_g4(h, LIM)["fonte"]
        self.assertTrue(t["so_conteudo"]["liberar"])  # 20 de 20: Wilson inferior acima de 0,80
        self.assertFalse(t["pior_caso"]["liberar"])  # 20 de 28 (ambiente contado como falha): abaixo do limiar
        self.assertTrue(t["liberar_pelo_denominador_escolhido"])  # contar_ambiente_no_n = False no limite sintético


if __name__ == "__main__":
    unittest.main()
