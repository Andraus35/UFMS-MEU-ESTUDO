"""Validação de ponta a ponta, OFFLINE e SINTÉTICA, do caminho do desempenho: números manuais -> entradas do piloto -> portão de promoção (repositório privado falso)
-> projeção que o Tutor e o Coach leem. Prova que as peças se encaixam; NÃO prova o GitHub real, a Zapia real nem uma sessão real lendo (ver os limites no E133)."""
import copy
import hashlib
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import piloto_entrada as pe  # noqa: E402
import projection_generator as proj  # noqa: E402
import promotion_gate as pg  # noqa: E402
import session_read_guard as g  # noqa: E402
import test_promotion_gate as tpg  # noqa: E402  (RepoFake e contexto do portão)
import test_projection_generator as tproj  # noqa: E402  (consentimento v4 sintético)
from private_persistence_guard import PersistenceBlocked  # noqa: E402

DADOS = {"agora": "2026-12-10T10:00:00-04:00", "caderno_id": "SINT-1", "topic_ids": ["GER-LEG"], "convencao": "answered_excludes_unanswered",
         "respondidas": 18, "nao_respondidas": 2, "acertos": 12, "erros": 6,
         "resultado_por_topico": [{"topic_id": "GER-LEG", "attempted": 18, "correct": 12}], "tentativa_em": "2026-12-10T09:30:00-04:00"}
AGORA = datetime(2026, 12, 10, 14, 0, tzinfo=timezone.utc)


def rodar_piloto(repo, **sobre):
    ctx = tpg.contexto(repo, agora=datetime(2026, 12, 10, 14, 0, tzinfo=timezone(timedelta(hours=-4))), **sobre)
    saidas = []
    for f in (pe.recomendacao, pe.resultado):
        _, bruto, _ = f(DADOS)
        saidas.append(pg.promover(bruto, ctx))
    return saidas


def registros(repo):
    return [json.loads(v) for _, v in sorted(repo.arquivos.items())]


class Ponta(unittest.TestCase):
    def test_piloto_promovido_vira_projecao_lida_pelo_tutor_e_pelo_coach(self):
        repo = tpg.RepoFake()
        rec, res = rodar_piloto(repo)
        self.assertEqual((rec["status"], res["status"]), ("COMMITTED", "COMMITTED"), (rec, res))
        self.assertEqual(len(repo.arquivos), 2)
        p = proj.gerar_projecao(registros(repo), tpg.TOPICS, tproj.consent(), AGORA)
        self.assertEqual([n["topico"] for n in p["niveis"]], ["Legislação geral e normas da UFMS"])
        self.assertIn(p["niveis"][0]["nivel"], g.NIVEIS)
        self.assertEqual(g.conferir_idade(p, AGORA, "prazo")["decisao"], "OK")
        # a projeção NÃO carrega números, ids de caderno ou texto: só nível, pendência e revisão
        texto = json.dumps(p, ensure_ascii=False)
        for proibido in ("SINT-1", "acertos", "erros", "attempted", "correct", "PILOTO-"):
            self.assertNotIn(proibido, texto)

    def test_flag_desligada_nao_grava_e_nao_ha_o_que_ler(self):
        repo = tpg.RepoFake()
        rec, res = rodar_piloto(repo, escritas_habilitadas=False)
        self.assertEqual(rec["status"], "NOT_IMPLEMENTED")
        self.assertIn(res["status"], ("NOT_IMPLEMENTED", "DENIED"))  # sem a recomendação gravada, o resultado cai antes na checagem de esquema
        self.assertEqual(repo.arquivos, {})
        p = proj.gerar_projecao([], tpg.TOPICS, tproj.consent(), AGORA)
        self.assertEqual(p["niveis"], [])

    def test_resultado_sem_recomendacao_previa_e_negado(self):
        repo = tpg.RepoFake()
        _, bruto, _ = pe.resultado(DADOS)
        r = pg.promover(bruto, tpg.contexto(repo, agora=datetime(2026, 12, 10, 14, 0, tzinfo=timezone(timedelta(hours=-4)))))
        self.assertEqual(r["status"], "DENIED")
        self.assertEqual(repo.arquivos, {})

    def test_repetir_o_piloto_e_idempotente(self):
        repo = tpg.RepoFake()
        rodar_piloto(repo)
        antes = dict(repo.arquivos)
        segundo = rodar_piloto(repo)
        self.assertEqual(repo.arquivos, antes)
        self.assertTrue(all(s["status"] == "COMMITTED" and s["ja_registrado"] for s in segundo), segundo)

    def test_consentimento_revogado_ou_sem_o_app_claude_bloqueia_a_leitura(self):
        repo = tpg.RepoFake()
        rodar_piloto(repo)
        for c in (tproj.consent(revoked_at="2026-12-10T12:00:00+00:00"), tproj.consent(inclui=["resultados_estudo", "plano_estudo"]), tproj.consent(version="v3")):
            with self.assertRaises(PersistenceBlocked):
                proj.gerar_projecao(registros(repo), tpg.TOPICS, c, AGORA)

    def test_projecao_velha_e_recusada_para_prazo_e_so_avisa_para_orientacao(self):
        repo = tpg.RepoFake()
        rodar_piloto(repo)
        p = proj.gerar_projecao(registros(repo), tpg.TOPICS, tproj.consent(), AGORA)
        depois = AGORA + timedelta(hours=100)
        self.assertEqual(g.conferir_idade(p, depois, "prazo")["decisao"], "RECUSA")
        self.assertEqual(g.conferir_idade(p, depois, "orientacao")["decisao"], "AVISO")

    def test_evento_marcado_como_teste_nao_entra_na_projecao(self):
        repo = tpg.RepoFake()
        rodar_piloto(repo)
        regs = registros(repo)
        for r in regs:
            r["envelope"]["sintetico"] = True
        p = proj.gerar_projecao(regs, tpg.TOPICS, tproj.consent(), AGORA)
        self.assertEqual(p["niveis"], [])


if __name__ == "__main__":
    unittest.main()
