"""PEND-01: ligação do runner ao ponto de entrada. GitHub FALSO em memória, chaves sintéticas, horário injetado."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import command_box_runner as cbr  # noqa: E402
import entrada_ligacao as el  # noqa: E402
import gates_entrada as ge  # noqa: E402
import plano_declarado as pd  # noqa: E402
import test_command_box as tcb  # noqa: E402
import test_command_box_runner as tr  # noqa: E402
import test_gates_entrada as tge  # noqa: E402
import test_plano_declarado as tpd  # noqa: E402

HEAD = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
H_PLANO, H_CMD = "2026-11-17T14:00:00Z", "2026-11-17T14:59:00Z"


class Base(tr.Base):
    def setUp(self):
        super().setUp()
        self.horarios = {}
        self.leituras = []
        self.contador = 0

    def horario(self, caminho):
        return self.horarios.get(caminho)

    def ler(self, caminho):
        self.leituras.append(caminho)
        return self.caixa.ler(caminho)

    def contexto_entrega(self, papel):
        return {"sha_contrato": tge.SHA, "edital": tge.EDITAL, "projecao": None, "recibo_esperado": tge.RECIBO}

    def gate(self, **mud):
        k = dict(ler_arquivo=self.ler, horario=self.horario, corretor=tge.corretor(), contexto_entrega=self.contexto_entrega, state_revision="rev-1")
        k.update(mud)
        return el.construir_gate(**k)

    def plano(self, nome="a.json", bruto=None, h_plano=H_PLANO, h_cmd=H_CMD):
        self.gh.repos[tr.ENTRADA]["files"]["comandos/planos/" + nome] = bruto if bruto is not None else tpd.raw(tpd.plano())
        self.horarios["comandos/planos/" + nome] = h_plano
        self.horarios["comandos/" + nome] = h_cmd

    def comando_ctx(self, **mud):
        return self.contexto(agora=tge.AGORA, **mud)


class SemGateTests(Base):
    def test_sem_a_chave_o_runner_se_comporta_como_antes(self):
        res = self.rodar(self.entrar("a.json", tcb.comando()), agora=tge.AGORA)
        self.assertEqual(self.unico(res)["status"], "PROMOVER")
        self.assertIn("comandos/validados/a.json", self.arquivos())


class ComGateTests(Base):
    def rodar_com_gate(self, *entradas, gate=None, **sobre):
        return self.rodar(*entradas, agora=tge.AGORA, gate_entrada=gate or self.gate(), **sobre)

    def test_caminho_feliz_promove_com_plano_antes_do_comando(self):
        self.plano()
        res = self.rodar_com_gate(self.entrar("a.json", tcb.comando()))
        self.assertEqual(self.unico(res)["status"], "PROMOVER", res)
        self.assertIn("comandos/validados/a.json", self.arquivos())
        self.assertNotIn("comandos/a.json", self.arquivos())

    def rejeitada(self, res, codigo_inicio):
        item = self.unico(res)
        self.assertEqual(item["status"], "DENIED", item)
        self.assertTrue(item["codigo"].startswith("GATE_" + codigo_inicio), item["codigo"])
        self.assertNotIn("comandos/validados/a.json", self.arquivos())
        self.assertIn("comandos/rejeitadas/a.json", self.arquivos())  # só código e id

    def test_plano_ausente_rejeita(self):
        self.rejeitada(self.rodar_com_gate(self.entrar("a.json", tcb.comando())), "PLANO_AUSENTE")

    def test_horario_indisponivel_rejeita(self):
        self.plano()
        self.horarios.pop("comandos/planos/a.json")
        self.rejeitada(self.rodar_com_gate(self.entrar("a.json", tcb.comando())), "HORARIO_INDISPONIVEL")

    def test_plano_depois_do_comando_ou_no_mesmo_instante_rejeita(self):
        for h_plano, h_cmd in ((H_CMD, H_PLANO), (H_PLANO, H_PLANO)):
            self.setUp()
            self.plano(h_plano=h_plano, h_cmd=h_cmd)
            self.rejeitada(self.rodar_com_gate(self.entrar("a.json", tcb.comando())), "PLANO_NAO_ANTECEDE_O_COMANDO")

    def test_plano_invalido_rejeita_com_codigo_sem_eco(self):
        self.plano(bruto=tpd.raw(tpd.plano(run_id="SEGREDO x")))
        res = self.rodar_com_gate(self.entrar("a.json", tcb.comando()))
        self.rejeitada(res, "PLANO_RUN")
        self.assertNotIn("SEGREDO", json.dumps(res) + json.dumps({k: v.decode("utf-8", "replace") for k, v in self.arquivos().items() if k.startswith("comandos/rejeitadas/")}))

    def test_chave_fora_da_lista_do_plano_rejeita(self):
        self.plano()
        self.rejeitada(self.rodar_com_gate(self.entrar("a.json", tcb.comando(idempotency_key="msg-00000099"))), "CHAVE_FORA_DO_PLANO")

    def test_recibo_do_start_do_plano_diferente_do_esperado_rejeita(self):
        p = tpd.plano()
        p["start"]["recibo"]["hashes"]["AGENTS.md"] = "c" * 64
        self.plano(bruto=tpd.raw(p))
        self.rejeitada(self.rodar_com_gate(self.entrar("a.json", tcb.comando())), "VERIFICADOR_RECUSOU")

    def test_erro_transitorio_de_leitura_mantem_a_entrada_e_nao_promove(self):
        self.plano()

        def falha(caminho):
            raise RuntimeError("API fora do ar")
        res = self.rodar_com_gate(self.entrar("a.json", tcb.comando()), gate=self.gate(ler_arquivo=falha))
        item = self.unico(res)
        self.assertEqual((item["status"], item.get("registro")), ("MANTIDA", "FALHOU"))
        self.assertIn("comandos/a.json", self.arquivos())  # a próxima execução repete
        self.assertNotIn("comandos/validados/a.json", self.arquivos())
        self.assertNotIn("comandos/rejeitadas/a.json", self.arquivos())

    def test_erro_transitorio_no_horario_tambem_mantem(self):
        self.plano()

        def falha(caminho):
            raise TimeoutError("sem resposta")
        res = self.rodar_com_gate(self.entrar("a.json", tcb.comando()), gate=self.gate(horario=falha))
        self.assertEqual(self.unico(res)["status"], "MANTIDA")
        self.assertIn("comandos/a.json", self.arquivos())

    def test_a_rejeicao_do_gate_nao_consome_o_nonce_nem_a_chave(self):
        self.rejeitada(self.rodar_com_gate(self.entrar("a.json", tcb.comando())), "PLANO_AUSENTE")
        self.assertEqual(self.com_prefixo("comandos/ledger/"), [])  # nada confirmado: o mesmo comando pode ser reenviado com plano
        self.plano(nome="b.json")
        res = self.rodar_com_gate(self.entrar("b.json", tcb.comando()))
        self.assertEqual(self.unico(res)["status"], "PROMOVER")

    def test_gate_so_roda_para_o_que_a_caixa_aceitaria(self):
        chamadas = []

        def espia(nome, bruto, ctx):
            chamadas.append(nome)
        res = self.rodar_com_gate(self.entrar("a.json", tcb.comando(signature="x" * 30)), gate=espia)
        self.assertEqual(self.unico(res)["status"], "DENIED")
        self.assertEqual(chamadas, [])  # a caixa recusou antes: o gate nem foi chamado

    def test_duas_entradas_iguais_na_mesma_execucao_nao_promovem_duas_vezes(self):
        self.plano("a.json")
        self.plano("b.json")
        c = tcb.comando()
        res = self.rodar_com_gate(self.entrar("a.json", c), self.entrar("b.json", dict(c, nonce="nonce-fake-0000000002")))
        status = sorted(i["status"] for i in res["itens"])
        self.assertNotEqual(status, ["PROMOVER", "PROMOVER"])

    def test_o_codigo_da_rejeicao_e_so_maiusculas_digitos_e_sublinhado(self):
        self.plano()
        res = self.rodar_com_gate(self.entrar("a.json", tcb.comando()), gate=lambda n, b, c: "texto com acento ç e /barra")
        codigo = self.unico(res)["codigo"]
        self.assertRegex(codigo, r"^GATE_[A-Z0-9_]{1,60}$")


class GateDiretoTests(Base):
    def test_o_mesmo_comando_duas_vezes_no_mesmo_gate_so_autoriza_a_primeira(self):
        self.plano()
        gate = self.gate()
        ctx = dict(self.contexto(agora=tge.AGORA), ledger=None)
        bruto = tcb.raw(tcb.comando())
        self.assertIsNone(gate("a.json", bruto, dict(ctx, ledger=cbr.command_box.agent_commands.CommandLedger())))
        segundo = gate("a.json", bruto, dict(ctx, ledger=cbr.command_box.agent_commands.CommandLedger()))
        self.assertEqual(segundo, "IDEMPOTENT_REPLAY")


class ContextoDeEntregaTests(unittest.TestCase):
    def test_recibo_esperado_do_repositorio_para_tutor_e_coach_e_none_para_zapia(self):
        f = el.contexto_entrega_do_repositorio(ROOT, HEAD)
        for papel in ("tutor", "coach"):
            c = f(papel)
            self.assertEqual(c["sha_contrato"], HEAD)
            self.assertEqual(c["recibo_esperado"]["sha"], HEAD)
            self.assertIsNone(c["projecao"])
        self.assertIsNone(f("zapia")["recibo_esperado"])

    def test_o_gate_aceita_com_o_recibo_real_do_repositorio(self):
        import start_receipt
        recibo = start_receipt.emitir(ROOT, HEAD, "tutor")
        p = tpd.plano()
        p["start"] = {"sha_contrato": HEAD, "recibo": recibo}
        gh = tr.tpr.GitHubFalso()
        arquivos = gh.repos[tr.ENTRADA]["files"]
        arquivos["comandos/planos/a.json"] = tpd.raw(p)
        gate = el.construir_gate(ler_arquivo=lambda c: arquivos.get(c), horario=lambda c: {"comandos/planos/a.json": H_PLANO, "comandos/a.json": H_CMD}[c],
                                 corretor=tge.corretor(), contexto_entrega=el.contexto_entrega_do_repositorio(ROOT, HEAD), state_revision="rev-1")
        ctx = tge.contexto()["caixa"]
        ctx["agora"] = tge.AGORA
        self.assertIsNone(gate("a.json", tcb.raw(tcb.comando()), ctx))


if __name__ == "__main__":
    unittest.main()
