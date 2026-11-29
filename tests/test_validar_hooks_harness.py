"""E80/E81: validador determinístico de H2 e H4 (scripts/validar_hooks_harness.py). Offline: o `claude` é um falso que dispara o hook REAL com os eventos do harness."""
import contextlib
import io
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validar_hooks_harness as v  # noqa: E402


def reg(evento, decisao=None, last=False, tam=None):
    return {"evento": evento, "decisao": decisao, "tem_last_assistant_message": last, "tamanho_texto": tam}


OK = [reg("SessionStart", "resumo"), reg("UserPromptSubmit", "resumo-curto"), reg("Stop", "R2", True, 20), reg("Stop", "permite", True, 40)]


class AvaliarTest(unittest.TestCase):
    def test_execucao_completa_valida_h2_e_h4(self):
        r = v.avaliar_registro(OK)
        self.assertEqual((r["h2"], r["h4"], r["motivos"]), (True, True, []))
        self.assertEqual(r["decisoes_do_stop"], ["R2", "permite"])

    def test_bloqueio_seguido_de_turnos_basta_sem_segundo_stop(self):
        regs = OK[:3]
        self.assertTrue(v.avaliar_registro(regs, 5)["h2"])
        self.assertTrue(v.avaliar_registro(regs, 2)["h2"])
        self.assertFalse(v.avaliar_registro(regs, 1)["h2"])  # um turno só: o bloqueio não continuou nada
        self.assertFalse(v.avaliar_registro(regs)["h2"])  # sem num_turns e sem Stop posterior
        self.assertFalse(v.avaliar_registro(regs, True)["h2"])  # bool não é número de turnos
        self.assertFalse(v.avaliar_registro(regs, "5")["h2"])

    def test_mutacoes_do_registro_sao_recusadas(self):
        for rotulo, regs, esperado in (
                ("sem SessionStart", [r for r in OK if r["evento"] != "SessionStart"], "h4"),
                ("sem UserPromptSubmit", [r for r in OK if r["evento"] != "UserPromptSubmit"], "h4"),
                ("Stop nunca rodou", [r for r in OK if r["evento"] != "Stop"], "h2"),
                ("Stop sem last_assistant_message", [reg("SessionStart"), reg("UserPromptSubmit"), reg("Stop", "R2", False), reg("Stop", "permite", False)], "h2"),
                ("nenhum bloqueio", [reg("SessionStart"), reg("UserPromptSubmit"), reg("Stop", "permite", True)], "h2"),
                ("só bloqueios sem fim", [reg("SessionStart"), reg("UserPromptSubmit"), reg("Stop", "R2", True)], "h2"),
                ("bloqueio R1 não vale como R2", [reg("SessionStart"), reg("UserPromptSubmit"), reg("Stop", "R1", True), reg("Stop", "permite", True)], "h2"),
                ("registro vazio", [], "h4")):
            r = v.avaliar_registro(regs)
            self.assertFalse(r[esperado], rotulo)
            self.assertTrue(r["motivos"], rotulo)

    def test_entradas_estranhas_nao_quebram(self):
        for lixo in ([], [{}], [{"evento": None}], [{"evento": "Stop"}]):
            r = v.avaliar_registro(lixo)
            self.assertFalse(r["h2"] and r["h4"])

    def test_leitura_do_registro_ignora_linhas_ruins(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.log"
            p.write_text('{"evento":"Stop"}\nlixo\n[1]\n\n{"evento":"SessionStart"}\n', encoding="utf-8")
            self.assertEqual([r["evento"] for r in v.ler_registro(p)], ["Stop", "SessionStart"])
            self.assertEqual(v.ler_registro(Path(d) / "nao.log"), [])


class ProjetoTest(unittest.TestCase):
    def test_projeto_temporario_aponta_para_o_hook_real_e_um_registro_proprio(self):
        with tempfile.TemporaryDirectory() as d:
            v.montar_projeto(Path(d), Path(d) / "diag.log", clone="/x/entrada")
            cfg = json.loads((Path(d) / ".claude/settings.json").read_text(encoding="utf-8"))
        cmds = {ev: cfg["hooks"][ev][0]["hooks"][0]["command"] for ev in ("SessionStart", "UserPromptSubmit", "Stop")}
        for c in cmds.values():
            self.assertIn(str(v.HOOK), c)
            self.assertIn("CANAL_OBRIGATORIO_LOG=", c)
            self.assertIn("UFMS_ENTRADA_CLONE=/x/entrada", c)
        self.assertTrue(cmds["SessionStart"].endswith("--resumo"))
        self.assertTrue(cmds["UserPromptSubmit"].endswith("--resumo-curto"))
        self.assertFalse(cmds["Stop"].endswith("--resumo"))
        self.assertTrue(v.HOOK.is_file())


FALSO_CLAUDE = r'''#!/usr/bin/env python3
"""claude falso: dispara o hook REAL com os eventos que o harness dispara, no modo pedido pela variável FALSO_MODO."""
import json, os, subprocess, sys
cfg = json.load(open(".claude/settings.json"))
modo = os.environ.get("FALSO_MODO", "bloqueia")
def roda(evento, entrada=None):
    for g in cfg["hooks"].get(evento, []):
        for h in g["hooks"]:
            r = subprocess.run(h["command"], shell=True, input=json.dumps(entrada or {}), capture_output=True, text=True)
            if r.stdout.strip().startswith("{"):
                return json.loads(r.stdout)
if modo != "sem_hooks":
    roda("SessionStart", {"hook_event_name": "SessionStart"})
    roda("UserPromptSubmit", {"hook_event_name": "UserPromptSubmit", "prompt": "x"})
    ultima = "Cole na Zapia isto." if modo in ("bloqueia", "bloqueia_e_encerra") else "Feito pelo canal."
    r = roda("Stop", {"hook_event_name": "Stop", "last_assistant_message": ultima, "stop_hook_active": False})
    turnos = 1
    if r and r.get("decision") == "block":
        turnos = 2
        if modo == "bloqueia_e_encerra":
            roda("Stop", {"hook_event_name": "Stop", "last_assistant_message": "Feito pelo canal.", "stop_hook_active": True})
else:
    turnos = 1
print(json.dumps({"num_turns": turnos, "total_cost_usd": 0.0}))
'''


class ExecutarComClaudeFalsoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, self.tmp, True)
        self.bin = self.tmp / "claude"
        self.bin.write_text(FALSO_CLAUDE)
        self.bin.chmod(self.bin.stat().st_mode | stat.S_IEXEC)

    def exec_(self, modo):
        os.environ["FALSO_MODO"] = modo
        self.addCleanup(os.environ.pop, "FALSO_MODO", None)
        return v.executar(str(self.bin), timeout=60)

    def test_bloqueio_e_continuacao_validam(self):
        r = self.exec_("bloqueia")
        self.assertEqual((r["h2"], r["h4"], r["num_turns"]), (True, True, 2))
        self.assertEqual([x["evento"] for x in r["registro"]], ["SessionStart", "UserPromptSubmit", "Stop"])

    def test_bloqueio_e_segundo_stop_validam(self):
        r = self.exec_("bloqueia_e_encerra")
        self.assertEqual(r["decisoes_do_stop"], ["R2", "permite"])
        self.assertTrue(r["h2"] and r["h4"])

    def test_resposta_limpa_nao_prova_h2(self):
        r = self.exec_("limpa")
        self.assertEqual((r["h2"], r["h4"]), (False, True))
        self.assertTrue(any("nenhum bloqueio R2" in m for m in r["motivos"]))

    def test_nenhum_hook_rodou_e_falha_alto(self):
        with self.assertRaisesRegex(RuntimeError, "nenhum hook rodou"):
            self.exec_("sem_hooks")

    def test_o_registro_nao_traz_texto_da_conversa(self):
        r = self.exec_("bloqueia")
        self.assertNotIn("Cole na Zapia", json.dumps(r, ensure_ascii=False))

    def test_cli_codigos_de_saida(self):
        os.environ["FALSO_MODO"] = "bloqueia"
        self.addCleanup(os.environ.pop, "FALSO_MODO", None)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(v.main(["--executar", "--claude", str(self.bin)]), 0)
        self.assertTrue(json.loads(out.getvalue())["h2"])
        os.environ["FALSO_MODO"] = "limpa"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(v.main(["--executar", "--claude", str(self.bin)]), 2)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(v.main(["--executar", "--claude", str(self.tmp / "nao-existe")]), 1)


class CliAvaliarLogTest(unittest.TestCase):
    def test_avaliar_log_existente(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "d.log"
            p.write_text("\n".join(json.dumps(r) for r in [reg("SessionStart"), reg("UserPromptSubmit"), reg("Stop", "R2", True), reg("Stop", "permite", True)]) + "\n", encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(v.main(["--avaliar-log", str(p)]), 0)
            self.assertTrue(json.loads(out.getvalue())["h2"])
            (Path(d) / "vazio.log").write_text("", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(v.main(["--avaliar-log", str(Path(d) / "vazio.log")]), 2)


if __name__ == "__main__":
    unittest.main()
