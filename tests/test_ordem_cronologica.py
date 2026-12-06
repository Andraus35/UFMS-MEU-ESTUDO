"""Regressão (06/12/2026): o histórico `dados` é listado por CAMINHO (data + hash); na mesma data uma tentativa pode vir antes da recomendação e reprovava eventos válidos."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import gp1_ingestion as gp1  # noqa: E402
from core import topic_rows  # noqa: E402

REC = {"event_id": "20261210-fff000000000", "type": "caderno_recomendado", "timestamp": "2026-12-10T09:00:00-04:00", "caderno_id": "X", "recommendation_id": "R1", "topic_ids": ["GER-LEG"]}
TENT = {"event_id": "20261210-000000000001", "type": "attempt_recorded", "schema_version": "1.0", "attempt_id": "A1", "recommendation_id": "R1", "platform_notebook_id": "X",
        "source_ref": "s", "recorded_at": "2026-12-10T10:00:00-04:00", "attempt_at": "2026-12-10T09:30:00-04:00", "total": 10, "acertos": 6, "erros": 4,
        "nao_respondidas": 0, "topic_results": [{"topic_id": "GER-LEG", "attempted": 10, "correct": 6}]}
TOPICOS = topic_rows(ROOT)


class Ordem(unittest.TestCase):
    def test_o_caso_que_quebrava_por_caminho_agora_valida(self):
        por_caminho = sorted([REC, TENT], key=lambda e: e["event_id"])
        self.assertEqual(por_caminho[0]["type"], "attempt_recorded")  # a premissa da regressão: tentativa antes da recomendação
        with self.assertRaises(ValueError):
            gp1.validate_attempt_events(por_caminho, TOPICOS, allow_private=True)
        self.assertTrue(gp1.validate_attempt_events(gp1.ordem_cronologica(por_caminho), TOPICOS, allow_private=True))

    def test_ordem_nao_depende_da_ordem_de_entrada(self):
        self.assertEqual(gp1.ordem_cronologica([TENT, REC]), gp1.ordem_cronologica([REC, TENT]))
        self.assertEqual([e["type"] for e in gp1.ordem_cronologica([TENT, REC])], ["caderno_recomendado", "attempt_recorded"])

    def test_recomendacao_vem_antes_mesmo_se_a_data_dela_for_posterior(self):
        # dado sintético incoerente, mas real o bastante: a dependência (recomendação) precede a data
        tardia = dict(REC, timestamp="2026-12-20T09:00:00-04:00")
        self.assertEqual([e["type"] for e in gp1.ordem_cronologica([TENT, tardia])], ["caderno_recomendado", "attempt_recorded"])

    def test_mesmo_instante_recomendacao_vem_antes_da_tentativa(self):
        t = dict(TENT, recorded_at=REC["timestamp"], attempt_at=None)
        self.assertEqual([e["type"] for e in gp1.ordem_cronologica([t, REC])], ["caderno_recomendado", "attempt_recorded"])

    def test_fusos_diferentes_comparam_em_utc(self):
        cedo = dict(REC, event_id="a", timestamp="2026-12-10T12:00:00+00:00")  # 12:00Z
        tarde = dict(REC, event_id="b", timestamp="2026-12-10T09:00:00-04:00")  # 13:00Z
        self.assertEqual([e["event_id"] for e in gp1.ordem_cronologica([tarde, cedo])], ["a", "b"])

    def test_evento_sem_data_legivel_vai_depois_dos_datados_do_mesmo_tipo(self):
        sem = dict(REC, event_id="z", timestamp="ontem")
        self.assertEqual([e["event_id"] for e in gp1.ordem_cronologica([sem, TENT, REC])], [REC["event_id"], "z", TENT["event_id"]])
        self.assertEqual(gp1.ordem_cronologica([{"x": 1}, REC])[-1], {"x": 1})  # nem dict de evento nem data: não quebra a ordenação

    def test_empate_total_desempata_por_event_id(self):
        a, b = dict(REC, event_id="a1"), dict(REC, event_id="b1", recommendation_id="R2")
        self.assertEqual([e["event_id"] for e in gp1.ordem_cronologica([b, a])], ["a1", "b1"])
        self.assertEqual([e["event_id"] for e in gp1.ordem_cronologica([a, b])], ["a1", "b1"])

    def test_correcao_depois_da_tentativa_no_mesmo_instante(self):
        corr = dict(TENT, type="attempt_corrected", event_id="20261210-000000000000", corrects_event_id=TENT["event_id"])
        ordem = [e["type"] for e in gp1.ordem_cronologica([corr, TENT, REC])]
        self.assertEqual(ordem, ["caderno_recomendado", "attempt_recorded", "attempt_corrected"])


if __name__ == "__main__":
    unittest.main()
