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
_GH_BASE = base.FAKE_GH.replace('print(S["eventos"] + (S["promove"] if put else 0))',
                                'print(S["eventos"] + (S["promove"] * int(open(D + "/puts_n").read()) if os.path.exists(D + "/puts_n") else 0))')
# `gh` falso: trata primeiro as chamadas do canal ENTR (gravar pelo gh do dono, abrir a issue de sinal, a Zapia SIMULADA copiando/respondendo, leituras) e delega o resto ao falso da promocao
_GH_ENTR = r'''#!/usr/bin/env python3
import base64, hashlib, json, os, sys
D = os.environ["FAKE_DIR"]
S = json.load(open(D + "/state.json"))
a = sys.argv[1:]
R = D + "/repo/"
def gravar(caminho, dados):
    os.makedirs(os.path.dirname(R + caminho), exist_ok=True); open(R + caminho, "wb").write(dados)
def campo(k):
    for i, x in enumerate(a):
        if x == "-f" and a[i + 1].startswith(k + "="): return a[i + 1][len(k) + 1:]
path = next((x for x in a if x.startswith("repos/")), "")
met = a[a.index("-X") + 1] if "-X" in a else "GET"
E = "repos/%(E)s/"
B = "comandos/engenharia/"
if a[0] == "api" and path.startswith(E + "commits?path=fila/entradas/"):
    if not os.path.exists(D + "/entrada_gravada.json"): sys.exit(1)
    print(S["commit"]); sys.exit(0)
if a[0] == "api" and path.startswith(E + "contents/" + B):
    rel = path[len(E + "contents/"):]
    open(D + "/calls.log", "a").write(" ".join(a[:4]) + " ...\n")
    if met == "PUT":
        if S.get("gravar_falha") == rel.split("/")[2]: sys.stderr.write("gh: erro\n"); sys.exit(1)
        gravar(rel, base64.b64decode(campo("content"))); sys.exit(0)
    if rel == B + "pedidos":
        nomes = sorted(os.listdir(R + B + "pedidos")) if os.path.isdir(R + B + "pedidos") else []
        print(" ".join(nomes) if "pedidos_previos" not in S else S["pedidos_previos"]); sys.exit(0)
    if os.path.isfile(R + rel):
        print(base64.b64encode(open(R + rel, "rb").read()).decode()); sys.exit(0)
    sys.stderr.write("gh: Not Found (HTTP 404)\n"); sys.exit(1)
if a[0] == "api" and met == "POST" and path == E + "issues":
    open(D + "/issues.log", "a").write(campo("title") + "\n")
    tit = campo("title"); id_ = tit.split()[1]
    if S.get("zapia") == "muda": sys.exit(0)
    ped = json.load(open(R + B + "pedidos/" + id_ + ".json")); nome = ped["params"]["nome"]
    dados = open(R + B + "entregas/" + nome, "rb").read()
    if S.get("zapia") == "parada":
        resp = {"id": id_, "pedido_sha16": ped["pedido_sha256"][:16], "estado": "PARADO", "codigo_parada": "BLOB_DIFERENTE", "itens": [{"rotulo": "motivo", "valor": "diferente"}]}
    else:
        blob = ped["params"]["blob_sha"] if S.get("zapia") != "eco_errado" else "0" * 40
        resp = {"id": id_, "pedido_sha16": ped["pedido_sha256"][:16], "estado": "RESPONDIDO", "itens": [{"rotulo": "entrega", "valor": nome + " " + blob}]}
        open(D + "/entrada_gravada.json", "wb").write(dados)  # a Zapia SIMULADA copia para fila/entradas
        n = int(open(D + "/puts_n").read()) if os.path.exists(D + "/puts_n") else 0
        open(D + "/puts_n", "w").write(str(n + 1))
    gravar(B + "respostas/" + id_ + ".json", json.dumps(resp).encode())
    if S.get("zapia") == "arquivo_alterado": gravar(B + "entregas/" + nome, b"adulterado")
    sys.exit(0)
''' % {"E": base.ENTRADA}
FAKE_GH = _GH_ENTR + _GH_BASE.split("\n", 1)[1].replace("import base64, json, os, sys\n", "", 1).replace("D = os.environ[\"FAKE_DIR\"]\nS = json.load(open(D + \"/state.json\"))\na = sys.argv[1:]\n", "", 1)
FAKE_CURL = "#!/usr/bin/env python3\nimport sys\nopen(__import__('os').environ['FAKE_DIR'] + '/curl.log', 'a').write(' '.join(sys.argv[1:]) + '\\n')\nsys.exit(99)\n"  # o piloto NAO usa mais curl: qualquer chamada e erro
FAKE_GIT = """#!/usr/bin/env python3
import os, shutil, sys
a = sys.argv[1:]  # simula `git -C <clone> pull --ff-only -q`: traz para o clone o que foi gravado no `entrada` falso
if a[0] == "-C" and a[2] == "pull":
    origem = os.environ["FAKE_DIR"] + "/repo"
    if os.path.isdir(origem): shutil.copytree(origem, a[1], dirs_exist_ok=True)
    sys.exit(0 if os.environ.get("FAKE_PULL_FALHA") is None else 1)
sys.exit(97)
"""
TOKEN = base.TOKEN
DADOS = {"agora": "2026-12-10T10:00:00-04:00", "caderno_id": "SINT-1", "topic_ids": ["GER-LEG"], "convencao": "answered_excludes_unanswered",
         "respondidas": 18, "nao_respondidas": 2, "acertos": 12, "erros": 6,
         "resultado_por_topico": [{"topic_id": "GER-LEG", "attempted": 18, "correct": 12}], "tentativa_em": "2026-12-10T09:30:00-04:00"}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.bin = self.tmp / "bin"; self.bin.mkdir()
        self.fake = self.tmp / "fake"; self.fake.mkdir()
        for nome, codigo in (("gh", FAKE_GH), ("curl", FAKE_CURL), ("git", FAKE_GIT)):
            (self.bin / nome).write_text(codigo)
            (self.bin / nome).chmod((self.bin / nome).stat().st_mode | stat.S_IXUSR)
        self.estado = {"privado": True, "variavel": True, "segredo": True, "consent": True, "fluxo": True,
                       "sha_fixado": base.SHA_FIXADO, "flag_fluxo": True, "flag_publica": False, "eventos": 3, "promove": 1,
                       "cabeca_avanca": True, "evento_existe": True,
                       "envelope": {"origem": "tutor", "entregue_por": "zapia", "escritor": "fluxo", "hash_corpo": "a" * 64, "validador_sha": "b" * 40},
                       "fila_consumida": True, "recibo": True, "curl_code": 201, "commit": base.COMMIT, "run_sha": base.COMMIT,
                       "tem_run": True, "run_status": "completed", "run_conc": "success", "log_flag_desligada": False, "zapia": "ok"}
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
               "PILOTO_ENTRADA_CLONE": str(self.clone), "PILOTO_PONTE_MANIFESTO": str(self.manifesto), **(extra or {})}
        return subprocess.run(["bash", str(SCRIPT), str(dados or self.dados)], input="".join(l + "\n" for l in entradas), capture_output=True, text=True, env=env, timeout=90)

    def log(self, nome):
        p = self.fake / nome
        return p.read_text() if p.exists() else ""


class CaminhoFelizTest(Base):
    def test_duas_entregas_pelo_canal_entr_sem_token_e_sem_mostrar_numeros(self):
        r = self.rodar(["PILOTO"])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ciclo do piloto conferido por leitura de volta e ponte efetiva", r.stdout)
        self.assertIn("VEREDITO: PONTE_EFETIVA_COM_RESSALVAS", r.stdout)
        self.assertEqual(r.stdout.count("o canal ENTR aceitou"), 2)
        self.assertEqual(r.stdout.count("dados ganhou exatamente 1 evento"), 2)
        self.assertEqual(r.stdout.count("a entrada saiu da fila"), 2)
        self.assertEqual(self.log("puts_n"), "2")
        self.assertEqual(self.log("issues.log").split("\n")[:2], ["ENTR ent-0001", "ENTR ent-0002"])
        self.assertIn("FECHE A JANELA", r.stdout)
        entrada = json.loads((self.fake / "entrada_gravada.json").read_text())
        self.assertNotIn("sintetico", entrada)  # entrada real: sem a marca de teste
        self.assertEqual(entrada["evento"]["type"], "attempt_recorded")  # a última entrega é o resultado
        self.assertEqual(self.log("curl.log"), "")  # sem curl e sem o zapia token
        self.assertNotIn("zapia token", r.stdout.replace("sem o zapia token", ""))
        for texto in (r.stdout, r.stderr, self.log("calls.log")):
            for numero in ('"acertos"', '"erros"', "attempted"):
                self.assertNotIn(numero, texto)


class PonteEfetivaTest(Base):
    def test_sem_entrega_aceita_pelo_canal_entr_a_volta_reprova_o_piloto(self):
        self.estado["zapia"] = "eco_errado"; self.salvar()
        r = self.rodar(["PILOTO"])
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("o canal ENTR NÃO aceitou", r.stdout)
        self.assertNotIn("ciclo do piloto conferido", r.stdout)

    def test_sem_manifesto_ou_sem_clone_a_ponte_nao_e_conferida(self):
        for extra in ({"PILOTO_PONTE_MANIFESTO": str(self.tmp / "nao_existe.json")}, {"PILOTO_ENTRADA_CLONE": str(self.tmp / "sem_clone")}):
            self.setUp()
            r = self.rodar(["PILOTO"], extra=extra)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("ponte NAO conferida", r.stdout)

    def test_elo_gemini_adulterado_reprova(self):
        (self.clone / "comandos" / "respostas" / "n1w-questao.json").write_bytes(b"adulterada")
        r = self.rodar(["PILOTO"])
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("GEMINI  GAP", r.stdout)
        self.assertIn("a ponte efetiva NAO foi provada", r.stdout)

    def test_manifesto_ilegivel_reprova_sem_derrubar_o_script(self):
        self.manifesto.write_text("{nao json", encoding="utf-8")
        r = self.rodar(["PILOTO"])
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("manifesto da ponte ilegivel", r.stdout)


class PreCondicoesTest(Base):
    def bloqueia(self, **mud):
        self.estado.update(mud); self.salvar()
        r = self.rodar(["PILOTO"])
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
        r = self.rodar(["PILOTO"], dados=ruim)
        self.assertEqual(r.returncode, 1); self.assertEqual(self.log("curl.log"), "")
        self.assertNotIn("13", r.stdout + r.stderr)

    def test_sem_a_palavra_de_confirmacao_nada_e_gravado(self):
        r = self.rodar([""]); self.assertEqual(r.returncode, 1); self.assertEqual(self.log("curl.log"), "")


class ContraprovasTest(Base):
    def rod(self, **mud):
        self.estado.update(mud); self.salvar()
        return self.rodar(["PILOTO"])

    def test_gravacao_da_entrega_ou_do_pedido_recusada_para_sem_seguir(self):
        for pasta in ("entregas", "pedidos"):
            self.setUp(); r = self.rod(gravar_falha=pasta)
            self.assertEqual(r.returncode, 1, pasta + r.stdout + r.stderr)
            self.assertEqual(self.log("puts_n"), "", pasta)
            self.assertEqual(self.log("issues.log"), "", pasta)  # sem pedido nao ha sinal

    def test_zapia_muda_parada_eco_errado_ou_arquivo_alterado_nao_entrega_o_resultado(self):
        for z in ("muda", "parada", "eco_errado", "arquivo_alterado"):
            self.setUp(); r = self.rod(zapia=z)
            self.assertEqual(r.returncode, 2, z + r.stdout + r.stderr)
            self.assertIn("o resultado NÃO foi entregue", r.stderr)
            self.assertEqual(self.log("issues.log").count("ENTR"), 1, z)  # so a recomendacao foi pedida
            self.assertNotIn("ciclo do piloto conferido", r.stdout)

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
