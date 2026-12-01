"""PEND-01: formato do plano declarado e leitor (horário do COMMIT), com contraprova e integração ao ponto de entrada."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import agent_commands  # noqa: E402
import gates_entrada as ge  # noqa: E402
import plano_declarado as pd  # noqa: E402
import test_gates_entrada as base  # noqa: E402

V = agent_commands.load_schema()["schema_version"]
CHAVE = "rotina-2026-11-17-briefing-dia"


def plano(**mud):
    p = {"schema_version": V, "run_id": "run-1", "chaves": [CHAVE], "operacoes": ["enviar_mensagem"], "destinos": ["proprietario"],
         "start": {"sha_contrato": base.SHA, "recibo": json.loads(json.dumps(base.RECIBO))}}
    p.update(mud)
    return p


def raw(p):
    return json.dumps(p, ensure_ascii=False).encode("utf-8")


COMMIT_PLANO = "2026-11-17T14:00:00Z"
COMMIT_CMD = "2026-11-17T14:59:00Z"


class LeitorTests(unittest.TestCase):
    def codigo(self, bruto, commit=COMMIT_PLANO):
        with self.assertRaises(pd.PlanoInvalido) as cm:
            pd.ler_plano(bruto, commit)
        return str(cm.exception)

    def test_plano_valido_vira_o_plano_do_ponto_de_entrada_com_o_horario_do_commit(self):
        r = pd.ler_plano(raw(plano()), COMMIT_PLANO)
        self.assertEqual((r["operacoes"], r["destinos"], r["chaves"]), (["enviar_mensagem"], ["proprietario"], [CHAVE]))
        self.assertEqual(r["declarado_em"], "2026-11-17T14:00:00+00:00")

    def test_forma_tipo_tamanho_e_json(self):
        self.assertEqual(self.codigo("texto"), "PLANO_TIPO")
        self.assertEqual(self.codigo(b"x" * (pd.MAX_BYTES + 1)), "PLANO_GRANDE")
        for ruim in (b"nao e json", b"[1]", b"\xff\xfe", b'{"run_id":"a","run_id":"b"}'):
            self.assertIn(self.codigo(ruim), ("PLANO_ILEGIVEL", "PLANO_CAMPOS"))
        self.assertEqual(self.codigo(raw(plano(extra=1))), "PLANO_CAMPOS")
        self.assertEqual(self.codigo(raw({k: v for k, v in plano().items() if k != "chaves"})), "PLANO_CAMPOS")

    def test_chave_duplicada_no_json_e_recusada(self):
        dup = ('{"schema_version":"%s","run_id":"a","run_id":"b","chaves":["k-00000001"],"operacoes":["enviar_mensagem"],"destinos":["proprietario"]}' % V).encode()
        self.assertEqual(self.codigo(dup), "PLANO_ILEGIVEL")

    def test_versao_e_run(self):
        for v in (V + "x", True, 1, None, ""):
            self.assertEqual(self.codigo(raw(plano(schema_version=v))), "PLANO_VERSAO")
        for run in ("", "a b", "x" * 65, 3, None, "../x"):
            self.assertEqual(self.codigo(raw(plano(run_id=run))), "PLANO_RUN")

    def test_chaves(self):
        for ch in ([], "k-00000001", [CHAVE, CHAVE], ["curta"], [3], [""], [f"k-{i:08d}" for i in range(pd.MAX_CHAVES + 1)]):
            self.assertEqual(self.codigo(raw(plano(chaves=ch))), "PLANO_CHAVES", ch)
        self.assertEqual(len(pd.ler_plano(raw(plano(chaves=[f"k-{i:08d}" for i in range(pd.MAX_CHAVES)])), COMMIT_PLANO)["chaves"]), pd.MAX_CHAVES)

    def test_operacoes_nunca_registrar_nem_desconhecida(self):
        for ops, dest in ((["registrar_resultado"], ["repo_privado_dados"]), (["inexistente"], ["proprietario"]), ([], []), (["enviar_mensagem", "enviar_mensagem"], ["proprietario"]), ("enviar_mensagem", ["proprietario"])):
            self.assertIn(self.codigo(raw(plano(operacoes=ops, destinos=dest))), ("PLANO_OPERACAO_FORA_DA_CAIXA", "PLANO_OPERACOES"), ops)

    def test_destinos_exatamente_os_designados(self):
        for dest in (["notebook_estudo"], ["proprietario", "agenda_proprietario"], ["proprietario", "proprietario"], []):
            self.assertIn(self.codigo(raw(plano(destinos=dest))), ("PLANO_DESTINOS_INCOERENTES", "PLANO_DESTINOS"), dest)
        r = pd.ler_plano(raw(plano(operacoes=["enviar_mensagem", "consultar_agenda_minima"], destinos=["proprietario", "agenda_proprietario"])), COMMIT_PLANO)
        self.assertEqual(len(r["operacoes"]), 2)

    def test_start_e_o_recibo_do_agente(self):
        bom = plano()["start"]
        for ruim in (None, {}, "x", {**bom, "extra": 1}, {"sha_contrato": "0" * 39, "recibo": bom["recibo"]}, {"sha_contrato": base.SHA, "recibo": {"sha": base.SHA}},
                     {"sha_contrato": base.SHA, "recibo": {"sha": base.SHA, "hashes": {}}}, {"sha_contrato": base.SHA, "recibo": {"sha": base.SHA, "hashes": {"AGENTS.md": "xyz"}}},
                     {"sha_contrato": base.SHA, "recibo": {"sha": "Z" * 40, "hashes": {"AGENTS.md": "a" * 64}}},
                     {"sha_contrato": base.SHA, "recibo": {"sha": base.SHA, "hashes": {f"a{i}.md": "a" * 64 for i in range(13)}}}):
            self.assertEqual(self.codigo(raw(plano(start=ruim))), "PLANO_START", ruim)
        self.assertEqual(pd.ler_plano(raw(plano()), COMMIT_PLANO)["start"], bom)

    def test_horario_do_commit(self):
        for h in ("2026-11-17T14:00:00", "lixo", None, 5, ""):
            self.assertEqual(self.codigo(raw(plano()), h), "HORARIO_INVALIDO", h)

    def test_o_plano_precisa_ser_anterior_ao_comando(self):
        pd.plano_antes_do_comando(COMMIT_PLANO, COMMIT_CMD)
        for plano_h, cmd_h in ((COMMIT_CMD, COMMIT_PLANO), (COMMIT_PLANO, COMMIT_PLANO), ("2026-11-17T14:00:00-03:00", "2026-11-17T16:59:59Z")):
            with self.assertRaises(pd.PlanoInvalido):
                pd.plano_antes_do_comando(plano_h, cmd_h)
        pd.plano_antes_do_comando("2026-11-17T14:00:00-03:00", "2026-11-17T17:00:01Z")  # fusos diferentes comparados em UTC

    def test_nao_ecoa_conteudo_no_erro(self):
        segredo = "SEGREDO-NAO-ECOAR"
        with self.assertRaises(pd.PlanoInvalido) as cm:
            pd.ler_plano(raw(plano(run_id=segredo + " x")), COMMIT_PLANO)
        self.assertNotIn(segredo, str(cm.exception))


class IntegracaoComOPontoDeEntradaTests(base.Base):
    def propor(self, bruto=None, commit_plano=COMMIT_PLANO, commit_cmd=COMMIT_CMD, **cmd_mud):
        p = pd.ler_plano(bruto or raw(plano()), commit_plano)
        pd.plano_antes_do_comando(commit_plano, commit_cmd)
        return base.proposta(cmd=base.comando(**cmd_mud), plano=p, start=p["start"], leituras_externas=pd.leituras_comprovadas(commit_cmd))

    def test_caminho_feliz_do_plano_ao_efeito(self):
        res, sink, gw = base.rodar(self.propor())
        self.assertEqual(res["status"], ge.EXECUTADO, res)

    def test_comando_com_chave_fora_da_lista_do_plano_e_recusado(self):
        res, sink, gw = base.rodar(self.propor(idempotency_key="msg-00000099"))
        self.zero(res, sink, "CHAVE_FORA_DO_PLANO", gw)

    def test_plano_commitado_depois_do_comando_nao_chega_ao_gateway(self):
        with self.assertRaises(pd.PlanoInvalido):
            self.propor(commit_plano=COMMIT_CMD, commit_cmd=COMMIT_PLANO)

    def test_a_biblioteca_confia_no_dicionario_e_o_runner_deve_montar_o_plano_so_por_ler_plano(self):
        p = self.propor()
        p["plano"]["declarado_em"] = "2026-11-17T01:00:00Z"  # o proponente tenta antedatar
        res, sink, gw = base.rodar(p)
        # a biblioteca do ponto de entrada ainda confia no dicionário recebido: a garantia é que o RUNNER monta o plano só por ler_plano
        self.assertEqual(res["status"], ge.EXECUTADO)

    def test_plano_diferente_muda_a_politica_e_invalida_a_capacidade_antiga(self):
        a = self.propor()
        b = self.propor(bruto=raw(plano(chaves=[CHAVE, "msg-00000001"])))
        ra = ge.montar_request(a, a["plano"], base.contexto())
        rb = ge.montar_request(b, b["plano"], base.contexto())
        self.assertNotEqual(ra["policy_sha"], rb["policy_sha"])


if __name__ == "__main__":
    unittest.main()
