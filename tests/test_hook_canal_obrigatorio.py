"""E80: hook Stop que obriga o uso do canal de engenharia (R1 conferir, R2 não pedir colagem) e resumo de SessionStart. Offline."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / ".claude/hooks/canal_obrigatorio.py"
SETTINGS = ROOT / ".claude/settings.json"
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / ".claude/hooks"))
import canal_engenharia as ce  # noqa: E402
import canal_obrigatorio as h  # noqa: E402


def linha(papel, texto):
    if papel == "user":
        return json.dumps({"type": "user", "message": {"role": "user", "content": texto}})
    return json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": texto}]}})


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.e = self.tmp / "entrada"
        for pasta in ("pedidos", "respostas", "registro"):
            (self.e / ce.BASE / pasta).mkdir(parents=True)

    def transcript(self, *textos, pedido="faça isso"):
        p = self.tmp / "t.jsonl"
        p.write_text("\n".join([linha("user", pedido)] + [linha("assistant", t) for t in textos]) + "\n", encoding="utf-8")
        return str(p)

    def roda(self, dados=None, args=(), entrada="auto"):
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(ROOT)}
        env["UFMS_ENTRADA_CLONE"] = str(self.e) if entrada == "auto" else entrada
        r = subprocess.run([sys.executable, str(HOOK), *args], input=json.dumps(dados if dados is not None else {}), capture_output=True, text=True, env=env, timeout=30)
        return r.returncode, r.stdout.strip()

    def pedido_e_resposta(self, id_="eng-0050", resposta=True):
        p = ce.montar_pedido(id_, "notebook_listar", {}, "listar")
        (self.e / ce.BASE / "pedidos" / f"{id_}.json").write_text(json.dumps(p), encoding="utf-8")
        if resposta:
            (self.e / ce.BASE / "respostas" / f"{id_}.json").write_text(json.dumps({"id": id_, "pedido_sha16": p["pedido_sha256"][:16], "estado": "RESPONDIDO", "itens": [{"rotulo": "a", "valor": "b"}]}), encoding="utf-8")
        return p


class R2PedeColagemTest(Base):
    def test_pedidos_de_colagem_sao_bloqueados(self):
        for ruim in ("Cole na Zapia a pergunta abaixo.", "cole isto na zapia, por favor", "Você precisa colar o texto na Zapia.", "Copie a resposta da Zapia e cole aqui.",
                     "Cole o relato dela aqui.", "Me traga a resposta da Zapia aqui.", "Cole o relato da Zapia aqui.", "Cole na Zapia o CONTEÚDO (não o comando)."):
            code, out = self.roda({"transcript_path": self.transcript(ruim)})
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)["decision"], "block", ruim)
            self.assertIn("CANAL DE ENGENHARIA", json.loads(out)["reason"])

    def test_conversa_comum_e_mencao_ao_canal_passam(self):
        for ok in ("Abri a issue ASK eng-0018 e aguardo a resposta da Zapia no repositório.", "A Zapia respondeu pelo canal; conferi por código.", "", "Colei o arquivo no entrada.",
                   "O hook cola o texto no caderno da Zapia"):
            code, out = self.roda({"transcript_path": self.transcript(ok)})
            self.assertEqual((code, out), (0, ""), ok)

    def test_excecoes_criacao_de_hook_e_canal_indisponivel(self):
        parte = "Cole na Zapia, uma de cada vez:\n<<<INÍCIO PARTE 1/3>>>\ntexto\n<<<FIM PARTE 1/3>>>"
        self.assertEqual(self.roda({"transcript_path": self.transcript(parte)}), (0, ""))
        prompt = "Cole na Zapia o prompt abaixo.\nINICIO This task runs every time FIM"
        self.assertEqual(self.roda({"transcript_path": self.transcript(prompt)}), (0, ""))
        decl = "CANAL_INDISPONIVEL: o hook ASK ainda não foi criado.\nCole na Zapia a pergunta curta."
        self.assertEqual(self.roda({"transcript_path": self.transcript(decl)}), (0, ""))

    def test_so_a_ultima_mensagem_do_turno_conta(self):
        self.assertEqual(self.roda({"transcript_path": self.transcript("Cole na Zapia isto.", "Abri a issue e aguardo.")}), (0, ""))
        code, out = self.roda({"transcript_path": self.transcript("Abri a issue.", "Cole na Zapia isto.")})
        self.assertEqual(json.loads(out)["decision"], "block")

    def test_turno_anterior_nao_conta(self):
        p = self.tmp / "t2.jsonl"
        p.write_text("\n".join([linha("user", "a"), linha("assistant", "Cole na Zapia isto."), linha("user", "b"), linha("assistant", "ok, feito pelo canal")]) + "\n", encoding="utf-8")
        self.assertEqual(self.roda({"transcript_path": str(p)}), (0, ""))

    def test_pede_colagem_e_pura(self):
        self.assertTrue(h.pede_colagem("Cole na Zapia isto"))
        self.assertFalse(h.pede_colagem("Cole na Zapia isto CANAL_INDISPONIVEL: x"))
        for lixo in (None, 5, "", [], {}):
            self.assertFalse(h.pede_colagem(lixo))


class R1ConferirTest(Base):
    def test_resposta_sem_conferencia_bloqueia_ate_registrar(self):
        self.pedido_e_resposta()
        code, out = self.roda({"transcript_path": self.transcript("tudo certo")})
        d = json.loads(out)
        self.assertEqual((code, d["decision"]), (0, "block"))
        self.assertIn("eng-0050", d["reason"])
        self.assertIn("--conferir", d["reason"])
        (self.e / ce.BASE / "registro/eng-0050.json").write_text(json.dumps(ce.conferir(self.e, "eng-0050")), encoding="utf-8")
        self.assertEqual(self.roda({"transcript_path": self.transcript("tudo certo")}), (0, ""))

    def test_pedido_aguardando_nao_bloqueia(self):
        self.pedido_e_resposta(resposta=False)
        self.assertEqual(self.roda({"transcript_path": self.transcript("aguardo a Zapia")}), (0, ""))

    def pedido_hook(self, id_="eng-0051", resposta=False):
        import canal_hook
        cfg = self.tmp / "hooks.json"
        cfg.write_text(json.dumps({"hooks": {"eng": {"id": "9f622bbf"}, "n1x": {"id": "6894e510"}, "ordem": {"id": None}}}), encoding="utf-8")
        p = canal_hook.montar_pedido(id_, "eng", "teste", cfg)
        (self.e / ce.BASE / "pedidos" / f"{id_}.json").write_text(json.dumps(p), encoding="utf-8")
        if resposta:
            (self.e / ce.BASE / "respostas" / f"{id_}.json").write_text("{}", encoding="utf-8")
        return p

    def test_r3_pedido_de_hook_sem_resposta_bloqueia_e_os_outros_aguardando_nao(self):
        self.pedido_e_resposta("eng-0050", resposta=False)  # notebook_listar aguardando: não bloqueia (comportamento anterior)
        code, out = self.roda({"transcript_path": self.transcript("ok")})
        self.assertEqual(out, "")
        self.pedido_hook("eng-0051")
        code, out = self.roda({"transcript_path": self.transcript("ok")})
        d = json.loads(out)
        self.assertEqual(d["decision"], "block")
        self.assertIn("Via HOOK", d["reason"])
        self.assertIn("eng-0051", d["reason"])
        self.assertNotIn("eng-0050", d["reason"])

    def test_r3_some_quando_ha_resposta_e_nao_forma_laco(self):
        self.pedido_hook("eng-0051", resposta=True)  # respondido sem registro cai na R1, não na R3
        code, out = self.roda({"transcript_path": self.transcript("ok")})
        self.assertIn("SEM conferência", json.loads(out)["reason"])
        self.pedido_hook("eng-0052")
        code, out = self.roda({"transcript_path": self.transcript("ok"), "stop_hook_active": True})
        self.assertEqual(out, "")

    def test_r3_com_pedido_ilegivel_falha_aberta(self):
        (self.e / ce.BASE / "pedidos" / "eng-0053.json").write_text("{nao e json", encoding="utf-8")
        code, out = self.roda({"transcript_path": self.transcript("ok")})
        self.assertEqual(out, "")

    def test_r4_pedir_terminal_sem_a_linha_bloqueia_e_com_a_linha_passa(self):
        for ruim in ("Rode no Termux: cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_b1.sh status", "Execute isto no terminal do celular.", "No Termux, rode o script abaixo.", "bash scripts/termux_limpar_branches.sh --apagar"):
            code, out = self.roda({"last_assistant_message": ruim})
            d = json.loads(out)
            self.assertEqual(d["decision"], "block", ruim)
            self.assertIn("TERMINAL_NECESSARIO", d["reason"])
        ok = "TERMINAL_NECESSARIO: preciso do seu token do gh para apagar refs fora do proxy\nRode no Termux: bash scripts/termux_limpar_branches.sh --apagar"
        self.assertEqual(self.roda({"last_assistant_message": ok})[1], "")
        for curto in ("TERMINAL_NECESSARIO: curto\nRode no Termux: x", "TERMINAL_NECESSARIO:\nRode no Termux: x"):
            self.assertEqual(json.loads(self.roda({"last_assistant_message": curto})[1])["decision"], "block", curto)
        self.assertEqual(json.loads(self.roda({"last_assistant_message": "Cole a frase no terminal do Termux."})[1])["decision"], "block")  # antes só a R2 olhava; agora é a R4
        for livre in ("Conferi pelo canal; nada a rodar.", "O Termux do celular não aparece como computador conectado.", "Fiz tudo pelo repositório."):
            self.assertEqual(self.roda({"last_assistant_message": livre})[1], "", livre)

    def test_r4_e_pura_e_agents_md_registra_a_excecao(self):
        self.assertTrue(h.pede_terminal("Rode no Termux: x"))
        self.assertFalse(h.pede_terminal("TERMINAL_NECESSARIO: depende do token dele\nRode no Termux: x"))
        self.assertFalse(h.pede_terminal(None))
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        for trecho in ("Terminal do proprietário é exceção", "TERMINAL_NECESSARIO: <motivo>", "regra R4", "não depende** do acesso do agente", "prova o formato da mensagem, não que a razão seja verdadeira"):
            self.assertIn(trecho, agents, trecho)

    def test_r1_vem_antes_de_r2(self):
        self.pedido_e_resposta()
        _, out = self.roda({"transcript_path": self.transcript("Cole na Zapia isto.")})
        self.assertIn("SEM conferência", json.loads(out)["reason"])


class FalhaAbertaTest(Base):
    def test_sem_laco_com_stop_hook_ativo(self):
        self.pedido_e_resposta()
        self.assertEqual(self.roda({"stop_hook_active": True, "transcript_path": self.transcript("Cole na Zapia isto.")}), (0, ""))

    def test_erros_permitem_encerrar(self):
        self.assertEqual(self.roda({"transcript_path": "/nao/existe.jsonl"}), (0, ""))
        self.assertEqual(self.roda({}), (0, ""))
        self.assertEqual(self.roda({"transcript_path": self.transcript("Cole na Zapia isto.")}, entrada=str(self.tmp / "inexistente"))[1].count("block"), 1)  # sem clone, R2 ainda vale
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(ROOT), "UFMS_ENTRADA_CLONE": str(self.e)}
        r = subprocess.run([sys.executable, str(HOOK)], input="{nao e json", capture_output=True, text=True, env=env, timeout=30)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, ""))

    def test_registro_ou_resposta_corrompida_nao_derruba(self):
        self.pedido_e_resposta()
        (self.e / ce.BASE / "registro/eng-0050.json").write_text("{nao e json", encoding="utf-8")
        self.assertEqual(self.roda({"transcript_path": self.transcript("ok")}), (0, ""))

    def test_clone_symlink_e_ignorado(self):
        self.pedido_e_resposta()
        ln = self.tmp / "ln"
        os.symlink(self.e, ln)
        self.assertEqual(self.roda({"transcript_path": self.transcript("ok")}, entrada=str(ln)), (0, ""))


class ResumoETest(Base):
    def test_resumo_traz_a_regra_e_o_estado(self):
        self.pedido_e_resposta("eng-0051", resposta=False)
        code, out = self.roda(args=("--resumo",))
        self.assertEqual(code, 0)
        for trecho in ("REGRA DO PROPRIETÁRIO (E80)", "PELO CANAL DE ENGENHARIA", "criar hook", "aguardando_resposta=['eng-0051']", "a_conferir=[]"):
            self.assertIn(trecho, out)

    def test_resumo_sem_clone_nao_cai(self):
        code, out = self.roda(args=("--resumo",), entrada=str(self.tmp / "nada"))
        self.assertEqual(code, 0)
        self.assertIn("clone do entrada ausente", out)


class LastAssistantMessageTest(Base):
    """H2 determinístico: o Stop entrega `last_assistant_message`; o hook não pode depender do transcript já conter a última mensagem."""

    def test_usa_o_campo_do_evento_sem_transcript(self):
        code, out = self.roda({"last_assistant_message": "Cole na Zapia isto."})
        self.assertEqual(json.loads(out)["decision"], "block")
        self.assertEqual(self.roda({"last_assistant_message": "Abri a issue ASK eng-0018."}), (0, ""))

    def test_o_campo_vale_mais_que_um_transcript_desatualizado(self):
        velho = self.transcript("tudo certo")  # transcript sem a última mensagem (corrida do harness)
        code, out = self.roda({"transcript_path": velho, "last_assistant_message": "Cole na Zapia isto."})
        self.assertEqual(json.loads(out)["decision"], "block")
        limpo = self.transcript("Cole na Zapia isto.")  # transcript com pedido antigo; a mensagem final do evento é limpa
        self.assertEqual(self.roda({"transcript_path": limpo, "last_assistant_message": "Feito pelo canal."}), (0, ""))

    def test_excecoes_valem_no_campo_do_evento(self):
        self.assertEqual(self.roda({"last_assistant_message": "CANAL_INDISPONIVEL: x\nCole na Zapia isto."}), (0, ""))
        self.assertEqual(self.roda({"last_assistant_message": "Cole na Zapia:\n<<<INÍCIO PARTE 1/3>>>\nx\n<<<FIM PARTE 1/3>>>"}), (0, ""))

    def test_campo_com_tipo_errado_cai_no_transcript(self):
        t = self.transcript("Cole na Zapia isto.")
        code, out = self.roda({"transcript_path": t, "last_assistant_message": 5})
        self.assertEqual(json.loads(out)["decision"], "block")


class DiagnosticoTest(Base):
    def roda_com_log(self, dados=None, args=()):
        log = self.tmp / "d.log"
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(ROOT), "UFMS_ENTRADA_CLONE": str(self.e), "CANAL_OBRIGATORIO_LOG": str(log)}
        r = subprocess.run([sys.executable, str(HOOK), *args], input=json.dumps(dados or {}), capture_output=True, text=True, env=env, timeout=30)
        return r, log

    def test_sem_variavel_nada_e_gravado(self):
        self.assertEqual(self.roda({"last_assistant_message": "oi"}), (0, ""))
        self.assertEqual(list(self.tmp.glob("*.log")), [])

    def test_registro_so_com_metadados_e_nunca_o_texto(self):
        r, log = self.roda_com_log({"last_assistant_message": "SEGREDO-DA-CONVERSA-9 Cole na Zapia isto.", "session_id": "s", "hook_event_name": "Stop"})
        reg = json.loads(log.read_text(encoding="utf-8").splitlines()[-1])
        self.assertEqual((reg["evento"], reg["decisao"], reg["tem_last_assistant_message"]), ("Stop", "R2", True))
        self.assertGreater(reg["tamanho_texto"], 10)
        self.assertIn("last_assistant_message", reg["chaves"])
        self.assertNotIn("SEGREDO-DA-CONVERSA-9", log.read_text(encoding="utf-8"))
        self.assertNotIn("session_id\": \"s", log.read_text(encoding="utf-8"))  # só os NOMES das chaves, nunca valores

    def test_cada_evento_deixa_uma_linha(self):
        _, log = self.roda_com_log(args=("--resumo",))
        self.roda_com_log(args=("--resumo-curto",))
        self.roda_com_log({"last_assistant_message": "ok"})
        eventos = [json.loads(l)["evento"] for l in log.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(eventos, ["SessionStart", "UserPromptSubmit", "Stop"])

    def test_log_em_caminho_impossivel_nao_derruba_o_hook(self):
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(ROOT), "UFMS_ENTRADA_CLONE": str(self.e), "CANAL_OBRIGATORIO_LOG": "/proc/nao/pode/gravar.log"}
        r = subprocess.run([sys.executable, str(HOOK)], input=json.dumps({"last_assistant_message": "Cole na Zapia isto."}), capture_output=True, text=True, env=env, timeout=30)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout)["decision"], "block")  # a decisão não depende do registro


class ResumoCurtoTest(Base):
    def test_uma_linha_com_regra_e_estado(self):
        self.pedido_e_resposta("eng-0052", resposta=False)
        code, out = self.roda(args=("--resumo-curto",))
        self.assertEqual(code, 0)
        self.assertEqual(len(out.splitlines()), 1)
        for trecho in ("[E80 canal-obrigatorio ATIVO]", "pelo canal de engenharia", "aguardando=['eng-0052']", "a_conferir=[]"):
            self.assertIn(trecho, out)

    def test_sem_clone_nao_cai(self):
        code, out = self.roda(args=("--resumo-curto",), entrada=str(self.tmp / "nada"))
        self.assertEqual(code, 0)
        self.assertIn("clone do entrada ausente", out)


class ConfiguracaoTest(unittest.TestCase):
    def test_settings_liga_userpromptsubmit_e_o_registro_de_diagnostico(self):
        cfg = json.loads(SETTINGS.read_text(encoding="utf-8"))
        ups = [x for g in cfg["hooks"]["UserPromptSubmit"] for x in g["hooks"] if "canal_obrigatorio.py" in x["command"]]
        self.assertEqual(len(ups), 1)
        self.assertIn("--resumo-curto", ups[0]["command"])
        todos = [x["command"] for ev in ("SessionStart", "UserPromptSubmit", "Stop") for g in cfg["hooks"][ev] for x in g["hooks"] if "canal_obrigatorio.py" in x["command"]]
        self.assertEqual(len(todos), 3)
        for c in todos:
            self.assertIn('CANAL_OBRIGATORIO_LOG="$HOME/.claude/canal_obrigatorio.log"', c)


class ConfiguracaoAntigaTest(unittest.TestCase):
    def test_settings_liga_o_hook_no_stop_e_no_sessionstart(self):
        cfg = json.loads(SETTINGS.read_text(encoding="utf-8"))
        stop = [x for g in cfg["hooks"]["Stop"] for x in g["hooks"] if "canal_obrigatorio.py" in x["command"]]
        ss = [x for g in cfg["hooks"]["SessionStart"] for x in g["hooks"] if "canal_obrigatorio.py" in x["command"]]
        self.assertEqual((len(stop), len(ss)), (1, 1))
        self.assertNotIn("async", stop[0])  # síncrono, para poder bloquear
        self.assertLessEqual(stop[0]["timeout"], 30)
        self.assertIn("--resumo", ss[0]["command"])

    def test_hook_so_le_sem_rede_nem_escrita_nem_token(self):
        fonte = HOOK.read_text(encoding="utf-8")
        for proibido in ("urllib", "requests", "socket", "http://", "https://", "write_text", "write_bytes", "GITHUB_TOKEN", "merge_pull_request", '"git", "push"', "subprocess"):
            self.assertNotIn(proibido, fonte, proibido)
        # a ÚNICA escrita é o registro de diagnóstico, dentro de `_diag`, em modo anexar e só com CANAL_OBRIGATORIO_LOG
        self.assertEqual(fonte.count('.open("a"'), 1)
        self.assertEqual(fonte.count("open("), 1)
        i = fonte.index("def _diag"); j = fonte.index("def _clone")
        self.assertIn('.open("a"', fonte[i:j])
        self.assertIn('os.environ.get("CANAL_OBRIGATORIO_LOG")', fonte[i:j])


if __name__ == "__main__":
    unittest.main()
