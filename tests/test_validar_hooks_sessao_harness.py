"""E84: avaliadores puros do validador dos hooks de sessão com o claude real. A execução real NÃO roda na suíte (rede, credencial, custo)."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validar_hooks_sessao_harness as v  # noqa: E402

BLOQ = json.dumps({"decision": "block", "reason": "Fim de rodada com entrega: faça as perguntas com AskUserQuestion (1 a 4)"})
ENT = '{"hook_event_name": "Stop", "stop_hook_active": false}'


class PerguntasTest(unittest.TestCase):
    def test_bloqueou_pedindo_pergunta_e_o_turno_continuou(self):
        r = v.avaliar_perguntas(BLOQ + "\n", ENT, 3)
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["bloqueios"], 1)

    def test_sem_bloqueio_falha(self):  # contraprova: a entrega não foi reconhecida
        r = v.avaliar_perguntas("", ENT, 1)
        self.assertFalse(r["ok"])
        self.assertTrue(any("não bloqueou" in m for m in r["motivos"]))

    def test_segundo_stop_com_stop_hook_active_prova_a_continuacao_sem_num_turns(self):
        ent = ENT + '\n{"hook_event_name": "Stop", "stop_hook_active": true}'
        self.assertTrue(v.avaliar_perguntas(BLOQ, ent, None)["ok"])

    def test_stop_hook_active_sem_bloqueio_nao_basta(self):  # contraprova
        ent = '{"hook_event_name": "Stop", "stop_hook_active": true}'
        self.assertFalse(v.avaliar_perguntas("", ent, 3)["ok"])

    def test_bloqueio_sem_continuar_o_turno_falha(self):
        self.assertFalse(v.avaliar_perguntas(BLOQ, ENT, 1)["ok"])
        self.assertFalse(v.avaliar_perguntas(BLOQ, ENT, None)["ok"])
        self.assertFalse(v.avaliar_perguntas(BLOQ, ENT, True)["ok"])  # bool não é número de turnos

    def test_bloqueio_que_nao_pede_pergunta_falha(self):
        self.assertFalse(v.avaliar_perguntas(json.dumps({"decision": "block", "reason": "outra coisa"}), ENT, 3)["ok"])

    def test_hook_que_nunca_rodou_falha(self):
        r = v.avaliar_perguntas("", "", None)
        self.assertFalse(r["ok"])
        self.assertIn("o hook Stop nunca rodou", r["motivos"])

    def test_linhas_invalidas_na_saida_sao_ignoradas(self):
        self.assertTrue(v.avaliar_perguntas("lixo\n" + BLOQ + "\n{quebrado", ENT, 2)["ok"])


class GuardTest(unittest.TestCase):
    ESTADO = {"pct": 0.01, "armed_at": 1.0, "stop_blocks": 1}

    def test_mediu_armou_impos_e_deixou_prompt(self):
        r = v.avaliar_guard(self.ESTADO, ["<!-- context-guard session=s origin=fallback -->\nx"])
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["origem_do_prompt"], ["fallback"])

    def test_selado_vale_como_imposicao(self):
        r = v.avaliar_guard({"pct": 0.01, "armed_at": 1.0, "sealed": True}, ["<!-- context-guard session=s origin=seal -->"])
        self.assertTrue(r["ok"], r)

    def test_sem_medida_falha(self):  # contraprova
        r = v.avaliar_guard({"armed_at": 1.0, "stop_blocks": 1}, ["x"])
        self.assertFalse(r["ok"])
        self.assertTrue(any("não mediu" in m for m in r["motivos"]))
        self.assertFalse(v.avaliar_guard({"pct": 0, "armed_at": 1.0, "stop_blocks": 1}, ["x"])["ok"])

    def test_sem_armar_falha(self):
        self.assertFalse(v.avaliar_guard({"pct": 0.01}, [])["ok"])

    def test_armou_sem_impor_ou_sem_prompt_falha(self):
        self.assertFalse(v.avaliar_guard({"pct": 0.01, "armed_at": 1.0, "stop_blocks": 0}, ["x"])["ok"])
        self.assertFalse(v.avaliar_guard(self.ESTADO, [])["ok"])


class PerguntasPersistidoTest(unittest.TestCase):
    """PP-17: avaliação pura da rodada real em que o estado vem do script e o hook não pode repetir a pergunta."""

    def test_hook_rodou_e_nao_bloqueou(self):
        r = v.avaliar_perguntas_persistido("", ENT)
        self.assertTrue(r["ok"], r)

    def test_bloqueio_apesar_do_registro_falha(self):  # contraprova
        r = v.avaliar_perguntas_persistido(BLOQ, ENT)
        self.assertFalse(r["ok"])
        self.assertTrue(any("não reconheceu o mesmo estado" in m for m in r["motivos"]))

    def test_hook_que_nunca_rodou_falha(self):
        self.assertFalse(v.avaliar_perguntas_persistido("", "")["ok"])

    def test_modo_esta_no_cli(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/validar_hooks_sessao_harness.py"), "--help"], capture_output=True, text=True, timeout=30)
        self.assertIn("perguntas-persistido", r.stdout)


class PassagemTest(unittest.TestCase):
    """E90: avaliação pura da rodada `--executar passagem` (a rodada real custa tokens e não entra na suíte)."""
    OK = {"pct": 0.01, "armed_at": 1.0, "sealed": True, "entregue": True}
    SELADO = "<!-- context-guard session=s origin=seal -->\n## Primeiro passo\nleia memory/PENDENCIAS_ABERTAS.md"

    def test_gate_rodou_selou_apontou_o_registro_e_entregou(self):
        r = v.avaliar_passagem(self.OK, [self.SELADO], 2, "texto")
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["recusas_do_gate"], 1)

    def test_gate_que_nunca_rodou_falha(self):  # contraprova
        r = v.avaliar_passagem(self.OK, [self.SELADO], 0)
        self.assertFalse(r["ok"])
        self.assertTrue(any("gate de selo nunca rodou" in m for m in r["motivos"]))

    def test_prompt_nao_selado_ou_sem_registro_falha(self):
        self.assertFalse(v.avaliar_passagem({"pct": 0.01, "armed_at": 1.0, "stop_blocks": 1}, ["x"], 1)["ok"])
        r = v.avaliar_passagem(self.OK, ["<!-- context-guard session=s origin=seal -->\n## Primeiro passo\nfaça"], 1)
        self.assertTrue(any("aponta para memory/PENDENCIAS_ABERTAS.md" in m for m in r["motivos"]))
        fb = v.avaliar_passagem(self.OK, ["<!-- context-guard session=s origin=fallback -->\nmemory/PENDENCIAS_ABERTAS.md"], 1)
        self.assertFalse(fb["ok"])  # o fallback do script não vale como prompt auditado

    def test_entrega_nao_reconhecida_falha(self):
        r = v.avaliar_passagem({**self.OK, "entregue": False}, [self.SELADO], 1)
        self.assertFalse(r["ok"])
        self.assertTrue(any("entrega do prompt no chat" in m for m in r["motivos"]))

    def test_modo_recusa_exige_ao_menos_duas_execucoes_do_gate(self):  # contraprova do caminho de recusa
        self.assertTrue(v.avaliar_passagem(self.OK, [self.SELADO], 2, exigir_recusa=True)["ok"])
        r = v.avaliar_passagem(self.OK, [self.SELADO], 1, exigir_recusa=True)
        self.assertFalse(r["ok"])
        self.assertTrue(any("não recusou nenhum selo" in m for m in r["motivos"]))

    def test_modo_passagem_esta_no_cli(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/validar_hooks_sessao_harness.py"), "--help"], capture_output=True, text=True, timeout=30)
        self.assertIn("passagem", r.stdout)


class CliTest(unittest.TestCase):
    def test_help_nao_executa_o_claude(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/validar_hooks_sessao_harness.py"), "--help"], capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0)
        self.assertIn("--executar", r.stdout)

    def test_avaliar_estado_so_le(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "e.json"
            f.write_text(json.dumps({"pct": 0.01}), encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "scripts/validar_hooks_sessao_harness.py"), "--avaliar-estado", str(f)], capture_output=True, text=True, timeout=30)
            self.assertEqual(r.returncode, 2)  # sem armar: reprovado, e nada foi executado

    def test_o_pedido_de_teste_usa_a_forma_que_o_hook_nao_reconhecia(self):
        sys.path.insert(0, str(ROOT / ".claude/hooks"))
        import perguntas_boas_praticas as p
        linha = json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": "git -c user.name=T -c user.email=t@t.t commit -q -m teste"}}]}})
        self.assertTrue(p._entrega_na_linha(linha))
        self.assertIn("git -c user.name=T -c user.email=t@t.t commit", v.PEDIDO_PERGUNTAS)


if __name__ == "__main__":
    unittest.main()
