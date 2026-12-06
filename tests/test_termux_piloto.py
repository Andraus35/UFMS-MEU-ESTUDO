"""RT (piloto): contraprovas de scripts/termux/piloto.sh com `gh` e `curl` FALSOS (sem rede, sem credencial). Números SINTÉTICOS."""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import test_piloto_ponte as tponte  # noqa: E402
import test_termux_prova_c5_promocao as base  # noqa: E402  (reaproveita o `gh` e o `curl` falsos, com a contagem ajustada às duas entregas)

SCRIPT = ROOT / "scripts/termux/piloto.sh"
FAKE_GH = base.FAKE_GH.replace('print(S["eventos"] + (S["promove"] if put else 0))',
                               'print(S["eventos"] + (S["promove"] * int(open(D + "/puts_n").read()) if os.path.exists(D + "/puts_n") else 0))')
FAKE_CURL = base.FAKE_CURL.replace('if S["curl_code"] == 201:',
                                   'if S["curl_code"] == 201:\n    n = int(open(D + "/puts_n").read()) if os.path.exists(D + "/puts_n") else 0\n    open(D + "/puts_n", "w").write(str(n + 1))')
TOKEN = base.TOKEN
DADOS = {"agora": "2026-12-10T10:00:00-04:00", "caderno_id": "SINT-1", "topic_ids": ["GER-LEG"], "convencao": "answered_excludes_unanswered",
         "respondidas": 18, "nao_respondidas": 2, "acertos": 12, "erros": 6,
         "resultado_por_topico": [{"topic_id": "GER-LEG", "attempted": 18, "correct": 12}], "tentativa_em": "2026-12-10T09:30:00-04:00"}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.bin = self.tmp / "bin"; self.bin.mkdir()
        self.fake = self.tmp / "fake"; self.fake.mkdir()
        for nome, codigo in (("gh", FAKE_GH), ("curl", FAKE_CURL)):
            (self.bin / nome).write_text(codigo)
            (self.bin / nome).chmod((self.bin / nome).stat().st_mode | stat.S_IXUSR)
        self.estado = {"privado": True, "variavel": True, "segredo": True, "consent": True, "fluxo": True,
                       "sha_fixado": base.SHA_FIXADO, "flag_fluxo": True, "flag_publica": False, "eventos": 3, "promove": 1,
                       "cabeca_avanca": True, "evento_existe": True,
                       "envelope": {"origem": "tutor", "entregue_por": "zapia", "escritor": "fluxo", "hash_corpo": "a" * 64, "validador_sha": "b" * 40},
                       "fila_consumida": True, "recibo": True, "curl_code": 201, "commit": base.COMMIT, "run_sha": base.COMMIT,
                       "tem_run": True, "run_status": "completed", "run_conc": "success", "log_flag_desligada": False}
        self.clone = self.tmp / "entrada"
        tponte.arvore(self.clone)  # arvore sintetica do `entrada` com os elos GEMINI, TEC e IDA
        self.manifesto = self.tmp / "ponte.json"
        self.manifesto.write_text(json.dumps({k: v for k, v in tponte.MANIFESTO.items() if k != "volta"}), encoding="utf-8")
        self.dados = self.tmp / "dados.json"
        self.dados.write_text(json.dumps(DADOS), encoding="utf-8")
        self.salvar()

    def salvar(self):
        (self.fake / "state.json").write_text(json.dumps(self.estado))

    def rodar(self, entradas, dados=None, extra=None):
        env = {**os.environ, "PATH": f"{self.bin}:{os.environ['PATH']}", "FAKE_DIR": str(self.fake), "PILOTO_TENTATIVAS": "2", "PILOTO_INTERVALO": "0",
               "PILOTO_ENTRADA_CLONE": str(self.clone), "PILOTO_PONTE_MANIFESTO": str(self.manifesto), "PILOTO_AUTORIA": "zapia_chat", **(extra or {})}
        return subprocess.run(["bash", str(SCRIPT), str(dados or self.dados)], input="".join(l + "\n" for l in entradas), capture_output=True, text=True, env=env, timeout=90)

    def log(self, nome):
        p = self.fake / nome
        return p.read_text() if p.exists() else ""


class CaminhoFelizTest(Base):
    def test_duas_entregas_conferidas_sem_mostrar_numeros_e_token_so_por_stdin(self):
        r = self.rodar(["PILOTO", TOKEN])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ciclo do piloto conferido por leitura de volta e ponte efetiva", r.stdout)
        self.assertIn("VEREDITO: PONTE_EFETIVA_COM_RESSALVAS", r.stdout)
        self.assertEqual(r.stdout.count("dados ganhou exatamente 1 evento"), 2)
        self.assertEqual(r.stdout.count("a entrada saiu da fila"), 2)
        self.assertEqual(self.log("puts_n"), "2")
        self.assertIn("FECHE A JANELA", r.stdout)
        entrada = json.loads((self.fake / "entrada_gravada.json").read_text())
        self.assertNotIn("sintetico", entrada)  # entrada real: sem a marca de teste
        self.assertEqual(entrada["evento"]["type"], "attempt_recorded")  # a última entrega é o resultado
        for texto in (r.stdout, r.stderr, self.log("curl.log"), self.log("calls.log")):
            self.assertNotIn(TOKEN, texto)
            for numero in ('"acertos"', '"erros"', "attempted"):
                self.assertNotIn(numero, texto)
        self.assertEqual(self.log("curl_stdin.log").count(TOKEN), 2)


class PonteEfetivaTest(Base):
    def test_roteiro_do_termux_sem_a_zapia_na_volta_reprova_o_piloto(self):
        r = self.rodar(["PILOTO", TOKEN], extra={"PILOTO_AUTORIA": "dono_com_token_da_zapia"})
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("ZAPIA_NAO_ENTREGOU_O_RESULTADO", r.stdout)
        self.assertIn("VEREDITO: PONTE_FALHA", r.stdout)
        self.assertNotIn("ponte efetiva (", r.stdout)
        self.assertNotIn("ciclo do piloto conferido", r.stdout)

    def test_sem_manifesto_ou_sem_clone_a_ponte_nao_e_conferida(self):
        for extra in ({"PILOTO_PONTE_MANIFESTO": str(self.tmp / "nao_existe.json")}, {"PILOTO_ENTRADA_CLONE": str(self.tmp / "sem_clone")}):
            self.setUp()
            r = self.rodar(["PILOTO", TOKEN], extra=extra)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("ponte NAO conferida", r.stdout)

    def test_elo_gemini_adulterado_reprova(self):
        (self.clone / "comandos" / "respostas" / "n1w-questao.json").write_bytes(b"adulterada")
        r = self.rodar(["PILOTO", TOKEN])
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("GEMINI  GAP", r.stdout)
        self.assertIn("a ponte efetiva NAO foi provada", r.stdout)

    def test_manifesto_ilegivel_reprova_sem_derrubar_o_script(self):
        self.manifesto.write_text("{nao json", encoding="utf-8")
        r = self.rodar(["PILOTO", TOKEN])
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("manifesto da ponte ilegivel", r.stdout)


class PreCondicoesTest(Base):
    def bloqueia(self, **mud):
        self.estado.update(mud); self.salvar()
        r = self.rodar(["PILOTO", TOKEN])
        self.assertEqual(r.returncode, 1, str(mud) + r.stdout + r.stderr)
        self.assertEqual(self.log("curl.log"), "", mud)  # nada foi gravado
        return r

    def test_janela_fechada_flag_publica_e_pecas_ausentes_bloqueiam(self):
        self.assertIn("NÃO está ligada", self.bloqueia(flag_fluxo=False).stderr)
        self.setUp(); self.assertIn("personal_results_writes_enabled", self.bloqueia(flag_publica=True).stderr)
        for mud in ({"privado": False}, {"variavel": False}, {"segredo": False}, {"consent": False}, {"fluxo": False}, {"sha_fixado": "abcdef12"}, {"fila_previa": 1}):
            self.setUp(); self.bloqueia(**mud)

    def test_sem_arquivo_de_dados_ou_com_dados_invalidos_bloqueia_sem_gravar(self):
        r = subprocess.run(["bash", str(SCRIPT)], capture_output=True, text=True, timeout=30); self.assertEqual(r.returncode, 1)
        ruim = self.tmp / "ruim.json"; ruim.write_text(json.dumps({**DADOS, "acertos": 13}), encoding="utf-8")
        r = self.rodar(["PILOTO", TOKEN], dados=ruim)
        self.assertEqual(r.returncode, 1); self.assertEqual(self.log("curl.log"), "")
        self.assertNotIn("13", r.stdout + r.stderr)

    def test_sem_a_palavra_de_confirmacao_nada_e_gravado(self):
        r = self.rodar(["", TOKEN]); self.assertEqual(r.returncode, 1); self.assertEqual(self.log("curl.log"), "")

    def test_token_fora_do_padrao_bloqueia_sem_curl(self):
        for tok in (TOKEN + "\r", TOKEN + "​", "github_pat_com espaco_no_meio_123456", "ghp_classico_0123456789"):
            self.setUp(); r = self.rodar(["PILOTO", tok]); self.assertEqual(r.returncode, 1, repr(tok)); self.assertEqual(self.log("curl.log"), "", repr(tok))


class ContraprovasTest(Base):
    def rod(self, **mud):
        self.estado.update(mud); self.salvar()
        return self.rodar(["PILOTO", TOKEN])

    def test_gravacao_recusada_para_sem_seguir(self):
        r = self.rod(curl_code=403); self.assertEqual(r.returncode, 1); self.assertEqual(self.log("puts_n"), "")

    def test_divergencias_param_depois_da_recomendacao_e_nao_entregam_o_resultado(self):
        for mud in ({"tem_run": False}, {"run_conc": "failure"}, {"log_flag_desligada": True}, {"promove": 0}, {"evento_existe": False}, {"fila_consumida": False}, {"recibo": False}):
            self.setUp(); r = self.rod(**mud)
            self.assertEqual(r.returncode, 2, str(mud) + r.stdout + r.stderr)
            self.assertEqual(self.log("puts_n"), "1", mud)  # só a recomendação foi entregue
            self.assertIn("o resultado NÃO foi entregue", r.stderr)

    def test_evento_marcado_como_teste_ou_com_autoria_errada_diverge(self):
        for env in ({"sintetico": True, "entregue_por": "zapia", "escritor": "fluxo"}, {"entregue_por": "humano", "escritor": "fluxo"}, {"entregue_por": "zapia", "escritor": "manual"}):
            self.setUp(); r = self.rod(envelope=env); self.assertEqual(r.returncode, 2, str(env))


if __name__ == "__main__":
    unittest.main()
