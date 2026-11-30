"""E90 (PASSAGEM-AUDITORIA): a auditoria de passagem por código e o selo do guard de contexto condicionado a ela.

Repositórios SINTÉTICOS em diretório temporário (origem bare + clone); nada toca o repositório real, exceto um teste de leitura dos gates.
Cada regra tem prova e contraprova: o teste falha se a regra deixar de reprovar o caso ruim.
"""
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import passagem_auditoria as pa  # noqa: E402

GUARD = ROOT / "scripts" / "claude_context_guard.py"
REGISTRO_OK = """# Pendências abertas (atualizado em 01/01/2020)
## 1. Decisões
1. ~~Mesclar o PR~~ RESOLVIDO: mesclado no commit 12d3c509.
## 2. Atos
- P11 e PP-01 são dele.
## 3. Limites
- n = 1; não provado.
## 4. Riscos
- WORKFLOW no limite.
"""
PROMPT = ("## Primeiro passo\nRode `python scripts/bootstrap.py --mode engineering` e leia memory/PENDENCIAS_ABERTAS.md antes de agir; depois siga a fila.\n"
          "## Estado\nBranch work no SHA abc123, testes verdes, PR 7 em draft; falta a revisão do dono do projeto e a CI do head.\n"
          "## Pendências\nPP-01 e P11 são atos dele; não fazer PR paralelo; ver memory/PENDENCIAS_ABERTAS.md para os limites e riscos; confirme o SHA remoto.\n")


def run(args, cwd, **kw):
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, **kw)
    assert r.returncode == 0, (args, r.stdout, r.stderr)
    return r.stdout.strip()


def git(root, *a):
    return run(["git", "-c", "user.name=T", "-c", "user.email=t@t.t", *a], root)


def escreve(root, rel, txt):
    p = Path(root) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(txt if isinstance(txt, str) else json.dumps(txt), encoding="utf-8")


class Repo(unittest.TestCase):
    """main enviada para a origem; branch `work` com o registro alterado e enviada."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.origin, self.root = base / "origin.git", base / "proj"
        run(["git", "init", "-q", "--bare", str(self.origin)], base)
        run(["git", "clone", "-q", str(self.origin), str(self.root)], base)
        git(self.root, "checkout", "-q", "-b", "main")
        escreve(self.root, "memory/PENDENCIAS_ABERTAS.md", REGISTRO_OK.replace("PP-01", "PP-01"))
        escreve(self.root, "memory/HANDOFF.md", "x\n**PONTO DE RETOMADA (PR #7 draft)** leia isto\n")
        escreve(self.root, "state/WORKFLOW.json", {"active": {"pr_number": 7}, "work_queue": [
            {"id": "ITEM-A", "deliverable": "docs/A.md"}, {"id": "ITEM-B", "deliverable": "docs/B.md"}]})
        escreve(self.root, "state/BLOCOS.json", {"blocos": [{"id": "B", "itens": ["ITEM-A", "ITEM-B"]}]})
        escreve(self.root, "ROADMAP.md", "RM-00 RM-09 P11 PP-01\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "base")
        git(self.root, "push", "-q", "-u", "origin", "main")
        git(self.root, "checkout", "-q", "-b", "work")
        escreve(self.root, "memory/PENDENCIAS_ABERTAS.md", REGISTRO_OK + "- nota do ciclo\n")
        git(self.root, "commit", "-q", "-am", "ciclo")
        git(self.root, "push", "-q", "-u", "origin", "work")

    def tearDown(self):
        self.tmp.cleanup()

    def pers(self, **kw):
        return pa.fase_persistencia(self.root, **kw)


class PersistenciaTests(Repo):
    def test_caminho_feliz(self):
        self.assertEqual(self.pers(), [])

    def test_registro_ausente(self):
        (self.root / pa.REGISTRO).unlink()
        self.assertIn("não existe", self.pers()[0])

    def test_secao_faltando_reprova(self):
        escreve(self.root, pa.REGISTRO, REGISTRO_OK.replace("## 4. Riscos", "## Riscos"))
        self.assertTrue(any("## 4." in f for f in self.pers()))

    def test_registro_nao_atualizado_no_ciclo_reprova_e_data_de_hoje_salva(self):
        git(self.root, "checkout", "-q", "main")  # sem diferença em relação à main e cabeçalho de 2020
        self.assertTrue(any("não foi atualizado neste ciclo" in f for f in self.pers(hoje=dt.date(2026, 11, 30))))
        hoje = dt.date(2026, 11, 30)
        escreve(self.root, pa.REGISTRO, REGISTRO_OK.replace("01/01/2020", "30/11/2026"))
        self.assertEqual(self.pers(hoje=hoje), [])

    def test_resolvido_sem_evidencia_reprova(self):
        escreve(self.root, pa.REGISTRO, REGISTRO_OK.replace("mesclado no commit 12d3c509", "ficou resolvido"))
        falhas = self.pers()
        self.assertEqual(len(falhas), 1)
        self.assertIn("sem evidência", falhas[0])

    def test_item_aberto_esquecido_reprova(self):
        escreve(self.root, "state/BLOCOS.json", {"blocos": [{"id": "B", "itens": ["ITEM-A", "ITEM-FANTASMA"]}]})
        self.assertTrue(any("ITEM-FANTASMA" in f for f in self.pers()))
        escreve(self.root, pa.REGISTRO, REGISTRO_OK + "- ITEM-FANTASMA segue aberto\n")  # registrado: passa
        self.assertEqual(self.pers(), [])

    def test_item_com_entrega_nao_e_cobrado(self):
        escreve(self.root, "docs/A.md", "feito")
        escreve(self.root, "docs/B.md", "feito")
        escreve(self.root, "state/BLOCOS.json", {"blocos": [{"id": "B", "itens": ["ITEM-A", "ITEM-B", "ITEM-SEM-FILA"]}]})
        self.assertEqual(len(self.pers()), 1)  # só o item sem entrega e fora do WORKFLOW e do registro


class SaneamentoTests(Repo):
    def test_limpo_e_enviado(self):
        self.assertEqual(pa.fase_saneamento(self.root), [])

    def test_arquivo_novo_fora_do_git_reprova(self):
        escreve(self.root, "so_no_container.txt", "x")
        self.assertTrue(any("não commitada" in f and "so_no_container.txt" in f for f in pa.fase_saneamento(self.root)))

    def test_alteracao_nao_commitada_reprova(self):
        escreve(self.root, "ROADMAP.md", "mudou\n")
        self.assertTrue(pa.fase_saneamento(self.root))

    def test_commit_nao_enviado_reprova(self):
        escreve(self.root, "ROADMAP.md", "mudou\n")
        git(self.root, "commit", "-q", "-am", "local")
        self.assertTrue(any("não enviado" in f for f in pa.fase_saneamento(self.root)))

    def test_sem_upstream_reprova(self):
        git(self.root, "checkout", "-q", "-b", "sem-upstream")
        self.assertTrue(any("upstream" in f for f in pa.fase_saneamento(self.root)))

    def test_fora_de_repositorio_reprova(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertTrue(pa.fase_saneamento(Path(d)))


class PromptTests(Repo):
    def test_prompt_valido(self):
        self.assertEqual(pa.fase_prompt(self.root, PROMPT), [])

    def test_prompt_vazio_ou_sem_registro_reprova(self):
        self.assertTrue(pa.fase_prompt(self.root, ""))
        self.assertTrue(any("não aponta" in f for f in pa.fase_prompt(self.root, PROMPT.replace("memory/PENDENCIAS_ABERTAS.md", "o registro"))))

    def test_sigla_desconhecida_em_pendencias_reprova(self):
        falhas = pa.fase_prompt(self.root, PROMPT.replace("PP-01 e P11", "PP-77 e P11"))
        self.assertEqual(len(falhas), 1)
        self.assertIn("PP-77", falhas[0])

    def test_sigla_desconhecida_fora_de_pendencias_nao_conta(self):
        self.assertEqual(pa.fase_prompt(self.root, PROMPT.replace("PR 7 em draft", "PP-77 em draft")), [])  # só a seção Pendências é cruzada


class DocsTests(Repo):
    def test_gate_reprovado_reprova(self):
        falhas = pa.fase_docs(self.root, gate=lambda root, nome, args: (nome != "doc_cohesion", "boom"))
        self.assertEqual(falhas, ["gate doc_cohesion reprovou: boom"])

    def test_todos_os_gates_verdes_e_ponteiro_ok(self):
        self.assertEqual(pa.fase_docs(self.root, gate=lambda *a: (True, "")), [])

    def test_handoff_sem_o_pr_ativo_reprova(self):
        escreve(self.root, "state/WORKFLOW.json", {"active": {"pr_number": 8}, "work_queue": []})
        self.assertTrue(any("#8" in f for f in pa.fase_docs(self.root, gate=lambda *a: (True, ""))))

    def test_handoff_sem_bloco_reprova(self):
        escreve(self.root, "memory/HANDOFF.md", "nada\n")
        self.assertTrue(any("PONTO DE RETOMADA" in f for f in pa.fase_docs(self.root, gate=lambda *a: (True, ""))))

    def test_os_cinco_gates_estao_declarados(self):
        self.assertEqual([n for n, _ in pa.GATES], ["bootstrap", "single_flow_gate", "governance_sync_gate", "doc_cohesion", "roadmap_gate"])
        for _, args in pa.GATES:
            self.assertTrue((ROOT / args[0]).is_file(), args[0])

    def test_gates_reais_passam_neste_repositorio(self):
        self.assertEqual(pa.fase_docs(ROOT), [])


class CliTests(Repo):
    def cli(self, *a, entrada=""):
        return subprocess.run([sys.executable, str(ROOT / "scripts/passagem_auditoria.py"), "--check", "--root", str(self.root), *a],
                              input=entrada, capture_output=True, text=True)

    def test_aprova_com_codigo_0(self):
        r = self.cli("--fases", "persistencia,saneamento,prompt", entrada=PROMPT)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("AUDITORIA OK", r.stdout)

    def test_reprova_com_codigo_2_e_linha_de_falha(self):
        escreve(self.root, "lixo.txt", "x")
        r = self.cli("--fases", "saneamento")
        self.assertEqual(r.returncode, 2)
        self.assertIn("FALHA saneamento", r.stdout)

    def test_fase_invalida(self):
        self.assertEqual(self.cli("--fases", "outra").returncode, 2)

    def test_json(self):
        escreve(self.root, "lixo.txt", "x")
        d = json.loads(self.cli("--fases", "saneamento", "--json").stdout)
        self.assertEqual(d["resultado"], "REPROVADA")


class GuardSeloTests(unittest.TestCase):
    """O selo do guard só sai depois dos `seal_gates` do projeto; o Stop só libera depois de o prompt aparecer na resposta."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.home, self.proj = base / "home", base / "proj"
        self.home.mkdir()
        self.proj.mkdir()
        run(["git", "init", "-q"], self.proj)
        escreve(self.proj, "scripts/gate.py", "import sys\nb=sys.stdin.read()\nif 'APROVADO' not in b:\n    print('FALHA prompt: sem a palavra mágica')\n    sys.exit(2)\n")
        self.cfg({"seal_gates": ["python3 scripts/gate.py"], "entregar_prompt_no_chat": True})
        self.env = {**os.environ, "CONTEXT_GUARD_HOME": str(self.home), "HOME": str(self.home), "CONTEXT_GUARD_WINDOW": "200000"}
        self.tr = base / "t.jsonl"
        self.body = PROMPT + "APROVADO\n"

    def tearDown(self):
        self.tmp.cleanup()

    def cfg(self, d):
        escreve(self.proj, ".claude/context-guard.json", d)

    def transcript(self, extra=(), tokens=100_000):
        rows = [{"type": "user", "message": {"content": "faça a tarefa"}},
                {"type": "assistant", "message": {"content": [{"type": "text", "text": "ok"}], "usage": {"input_tokens": tokens}}}, *extra]
        self.tr.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

    def hook(self, ev):
        r = subprocess.run([sys.executable, str(GUARD), ev], input=json.dumps({"session_id": "s1", "cwd": str(self.proj), "transcript_path": str(self.tr)}),
                           capture_output=True, text=True, env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout) if r.stdout.strip() else None

    def seal(self, body=None):
        return subprocess.run([sys.executable, str(GUARD), "seal", "--session", "s1", "--cwd", str(self.proj)], input=body or self.body,
                              capture_output=True, text=True, env=self.env)

    def prompts(self):
        return list((self.home / ".claude" / "handoffs").glob("*/NEXT_SESSION_PROMPT.md"))

    def state(self):
        return json.loads(next((self.home / ".claude" / "context-guard" / "state").glob("*.json")).read_text(encoding="utf-8"))

    def test_gate_aprova_e_sela_recebendo_o_prompt_por_stdin(self):
        r = self.seal()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(self.prompts()), 1)

    def test_gate_reprova_nao_sela_nem_grava(self):
        r = self.seal(body=PROMPT)  # sem a palavra mágica
        self.assertEqual(r.returncode, 3)
        self.assertIn("RECUSADO", r.stderr)
        self.assertIn("FALHA prompt", r.stderr)
        self.assertEqual(self.prompts(), [])

    def test_gate_que_reprova_nao_marca_o_estado_como_selado(self):
        self.transcript()
        self.hook("UserPromptSubmit")
        self.seal(body=PROMPT)
        self.assertFalse(self.state().get("sealed"))
        self.assertTrue(self.hook("Stop")["decision"] == "block")  # continua preso ao selo

    def test_seal_gates_so_aceita_script_do_projeto(self):
        alvo = Path(self.tmp.name) / "executou.txt"
        for ruim in (f"bash -c 'touch {alvo}'", f"python3 ../x.py", f"python3 /etc/passwd", f"touch {alvo}", f"python3 -c 'open(\"{alvo}\",\"w\")'"):
            self.cfg({"seal_gates": [ruim]})
            r = self.seal()
            self.assertEqual(r.returncode, 3, ruim)
            self.assertIn("seal_gates inválido", r.stderr)
            self.assertFalse(alvo.exists(), ruim)
        self.assertEqual(self.prompts(), [])

    def test_gate_ausente_recusa(self):
        self.cfg({"seal_gates": ["python3 scripts/nao_existe.py"]})
        r = self.seal()
        self.assertEqual(r.returncode, 3)
        self.assertIn("gate ausente", r.stderr)

    def test_sem_seal_gates_o_comportamento_antigo_continua(self):
        self.cfg({})
        self.assertEqual(self.seal(body=PROMPT).returncode, 0)

    def test_forma_invalida_ainda_e_recusada_antes_dos_gates(self):
        self.assertEqual(self.seal(body="## Primeiro passo\nx APROVADO").returncode, 2)

    def armar_e_selar(self):
        self.transcript()
        self.hook("UserPromptSubmit")
        self.assertEqual(self.seal().returncode, 0)

    def test_stop_bloqueia_ate_o_prompt_aparecer_no_chat(self):
        self.armar_e_selar()
        self.assertEqual(self.state()["prompt_snippets"][0][:20], "## Primeiro passo Ro")
        r = self.hook("Stop")
        self.assertEqual(r["decision"], "block")
        self.assertIn("NÃO aparece na sua resposta", r["reason"])
        self.transcript(extra=[{"type": "assistant", "message": {"content": [{"type": "text", "text": "```\n" + self.body + "\n```"}]}}])
        self.assertIsNone(self.hook("Stop"))
        self.assertTrue(self.state()["entregue"])

    def test_o_prompt_so_dentro_do_comando_de_selo_nao_conta_como_entrega(self):
        self.armar_e_selar()
        self.transcript(extra=[{"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": self.body}}]}}])
        self.assertEqual(self.hook("Stop")["decision"], "block")

    def test_prompt_de_turno_anterior_nao_conta(self):
        self.armar_e_selar()
        antes = {"type": "assistant", "message": {"content": [{"type": "text", "text": self.body}]}}
        novo = {"type": "user", "message": {"content": "continue"}}
        self.transcript(extra=[antes, novo])
        self.assertEqual(self.hook("Stop")["decision"], "block")

    def test_resselar_exige_nova_entrega(self):
        self.armar_e_selar()
        self.transcript(extra=[{"type": "assistant", "message": {"content": [{"type": "text", "text": self.body}]}}])
        self.assertIsNone(self.hook("Stop"))
        self.assertEqual(self.seal(body=PROMPT + "Nova pendência registrada depois da entrega, com mais texto para mudar o final. APROVADO\n").returncode, 0)
        self.assertFalse(self.state()["entregue"])
        self.assertEqual(self.hook("Stop")["decision"], "block")

    def test_sem_a_chave_a_entrega_nao_e_exigida(self):
        self.cfg({"seal_gates": ["python3 scripts/gate.py"]})
        self.armar_e_selar()
        self.assertIsNone(self.hook("Stop"))

    def test_nunca_prende_a_sessao_alem_do_limite_de_bloqueios(self):
        self.cfg({"seal_gates": ["python3 scripts/gate.py"], "entregar_prompt_no_chat": True, "max_stop_blocks": 2})
        self.armar_e_selar()
        self.assertEqual(self.hook("Stop")["decision"], "block")
        self.assertEqual(self.hook("Stop")["decision"], "block")
        self.assertIsNone(self.hook("Stop"))

    def test_instrucao_menciona_auditoria_e_entrega(self):
        self.transcript()
        txt = self.hook("UserPromptSubmit")["hookSpecificOutput"]["additionalContext"]
        self.assertIn("AUDITORIA de passagem", txt)
        self.assertIn("ENTREGAR O PROMPT NO CHAT", txt)

    def test_config_real_do_projeto_declara_a_auditoria(self):
        c = json.loads((ROOT / ".claude/context-guard.json").read_text(encoding="utf-8"))
        self.assertEqual(c["seal_gates"], ["python3 scripts/passagem_auditoria.py --check"])
        self.assertTrue(c["entregar_prompt_no_chat"])
        self.assertTrue((ROOT / "scripts/passagem_auditoria.py").is_file())


if __name__ == "__main__":
    unittest.main()
