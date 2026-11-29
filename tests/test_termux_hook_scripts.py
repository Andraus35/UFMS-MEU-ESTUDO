"""PP-13 : pedido_hook.sh, partes_hook.sh e diag_salvar.sh versionados. Offline, sem Zapia, sem rede, sem gh."""
import contextlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import agendar_rotina as ar  # noqa: E402
import zapia_n1_prep as prep  # noqa: E402

TERMUX = ROOT / "scripts/termux"
PEDIDO, PARTES, DIAG = TERMUX / "pedido_hook.sh", TERMUX / "partes_hook.sh", TERMUX / "diag_salvar.sh"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.n1 = self.tmp / "n1"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(prep.main(["--saida", str(self.n1), "--prefixo", "n1f"]), 0)
        self.bin = self.tmp / "bin"
        self.bin.mkdir()

    def roda(self, script, *args, path_extra=True):
        env = {**os.environ, "N1_DIR": str(self.n1), "HOME": str(self.tmp)}
        env["PATH"] = (str(self.bin) + ":" if path_extra else "") + env["PATH"]
        return subprocess.run(["bash", str(script), *args], capture_output=True, text=True, env=env, timeout=60)

    def hook(self):
        return (self.n1 / "hook.txt").read_text(encoding="utf-8")

    def pedido_ok(self):
        r = self.roda(PEDIDO)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return r


class ModoDosArquivosTest(unittest.TestCase):
    def test_scripts_existem_sao_bash_e_executaveis(self):
        for s in (PEDIDO, PARTES, DIAG):
            texto = s.read_text(encoding="utf-8")
            self.assertTrue(texto.startswith("#!/data/data/com.termux/files/usr/bin/bash\n"), s.name)
            self.assertIn("set -eu", texto)
            self.assertTrue(s.stat().st_mode & stat.S_IXUSR, s.name)

    def test_nenhum_script_toca_a_rede_nem_o_gh_nem_o_token(self):
        for s in (PEDIDO, PARTES, DIAG):
            texto = s.read_text(encoding="utf-8")
            executavel = "\n".join(l for l in texto.splitlines() if not l.lstrip().startswith("#"))
            for proibido in ("curl", "gh api", "gh auth", "wget", "git push", "TOKEN", "ghp_", "github_pat_"):
                self.assertNotIn(proibido, executavel, f"{s.name}: {proibido}")


class PedidoHookTest(Base):
    def test_renderiza_o_mesmo_texto_do_modelo_e_cabe_nos_4000(self):
        r = self.pedido_ok()
        meta = json.loads((self.n1 / "meta.json").read_text(encoding="utf-8"))
        import renderiza_hook_n1 as rh
        self.assertEqual(self.hook(), rh.renderizar(meta))
        self.assertLessEqual(len(self.hook()), ar.LIMITE_TAREFA_HOOK)
        self.assertIn(f"{len(self.hook())} caracteres", r.stdout)
        self.assertIn("SINAL", self.hook())

    def test_nao_regera_nonce_nem_hash(self):
        antes = (self.n1 / "meta.json").read_bytes()
        self.pedido_ok()
        self.assertEqual((self.n1 / "meta.json").read_bytes(), antes)
        for nome, info in json.loads(antes)["itens"].items():
            self.assertIn(nome + "=" + info["hash_corpo"], self.hook())

    def test_sem_meta_ou_meta_ruim_bloqueia(self):
        (self.n1 / "meta.json").unlink()
        self.assertEqual(self.roda(PEDIDO).returncode, 1)
        (self.n1 / "meta.json").write_text("{}", encoding="utf-8")
        self.assertEqual(self.roda(PEDIDO).returncode, 1)
        (self.n1 / "meta.json").write_text("nao e json", encoding="utf-8")
        self.assertEqual(self.roda(PEDIDO).returncode, 1)

    def test_hash_invalido_no_meta_bloqueia(self):
        meta = json.loads((self.n1 / "meta.json").read_text(encoding="utf-8"))
        meta["itens"][sorted(meta["itens"])[0]]["hash_corpo"] = "xyz"
        (self.n1 / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
        self.assertEqual(self.roda(PEDIDO).returncode, 1)


class PartesHookTest(Base):
    def setUp(self):
        super().setUp()
        self.pedido_ok()

    def partes(self):
        out = []
        for k in (1, 2, 3):
            r = self.roda(PARTES, str(k))
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            msg = (self.n1 / f"mensagem-{k}.txt").read_text(encoding="utf-8")
            m = re.search(rf"<<<INÍCIO PARTE {k}/3>>>\n(.*?)\n<<<FIM PARTE {k}/3>>>\n", msg, re.S)
            self.assertIsNotNone(m, k)
            out.append((msg, m.group(1)))
        return out

    def test_as_tres_partes_remontam_o_hook_byte_a_byte(self):
        p = self.partes()
        self.assertEqual(" ".join(x[1] for x in p), self.hook())
        self.assertTrue(all(len(x[1]) < len(self.hook()) for x in p))

    def test_cada_mensagem_cabe_no_chat_e_as_partes_1_e_2_mandam_so_guardar(self):
        p = self.partes()
        for msg, _ in p:
            self.assertLess(len(msg), 4000)
        self.assertIn("SEM criar nada", p[0][0])
        self.assertIn("SEM criar nada", p[1][0])
        self.assertNotIn("crie UM hook", p[0][0] + p[1][0])

    def test_mensagem_3_traz_tamanho_prefixo_e_filtro_do_kit(self):
        msg = self.partes()[2][0]
        self.assertIn(f"exatamente {len(self.hook())} caracteres", msg)
        self.assertIn("SINAL n1f (com ' n1f' no fim)", msg)
        self.assertIn("senders: notifications@github.com", msg)
        self.assertIn("não envie o parâmetro enabled", msg)
        self.assertNotIn("n1e", msg)
        self.assertNotIn("3947", msg)

    def test_as_perguntas_de_conferencia_citam_frases_que_existem_no_hook(self):
        msg = self.partes()[2][0]
        frases = re.findall(r"contém a frase '([^']+)'", msg)
        self.assertEqual(len(frases), 4)
        for f in frases:
            self.assertIn(f, self.hook(), f)  # a resposta certa é SIM; a frase da cópia antiga ('go to the next command') nunca constou do hook
        self.assertNotIn("go to the next command", msg)

    def test_pergunta_cuja_frase_sumiu_do_hook_seria_pega(self):
        msg = self.partes()[2][0]
        velho = self.hook().replace("No citation is not an error: keep RESPONDIDO.", "")
        frases = re.findall(r"contém a frase '([^']+)'", msg)
        self.assertTrue(any(f not in velho for f in frases))

    def test_usa_a_area_de_transferencia_so_se_existir(self):
        r = self.roda(PARTES, "1")
        self.assertIn("Sem termux-clipboard-set", r.stdout)
        clip = self.bin / "termux-clipboard-set"
        clip.write_text(f'#!/usr/bin/env bash\ncat > "{self.tmp}/clip.txt"\n')
        clip.chmod(clip.stat().st_mode | stat.S_IEXEC)
        r = self.roda(PARTES, "1")
        self.assertIn("Copiada", r.stdout)
        self.assertEqual((self.tmp / "clip.txt").read_text(encoding="utf-8"), (self.n1 / "mensagem-1.txt").read_text(encoding="utf-8"))

    def test_uso_invalido_e_arquivos_faltando(self):
        for arg in ("0", "4", "x", ""):
            self.assertEqual(self.roda(PARTES, arg).returncode, 2, arg)
        self.assertEqual(self.roda(PARTES).returncode, 2)
        (self.n1 / "hook.txt").unlink()
        self.assertEqual(self.roda(PARTES, "1").returncode, 1)

    def test_hook_vazio_acima_do_teto_ou_sem_espaco_bloqueia(self):
        for conteudo in ("", "x " * 2100, "a" * 3000):  # 4200 caracteres COM espaços: só o teto recusa
            (self.n1 / "hook.txt").write_text(conteudo, encoding="utf-8")
            r = self.roda(PARTES, "1")
            self.assertEqual(r.returncode, 1, len(conteudo))
            self.assertIn("BLOQUEADO", r.stdout + r.stderr)

    def test_meta_sem_item_fonte_bloqueia(self):
        meta = json.loads((self.n1 / "meta.json").read_text(encoding="utf-8"))
        meta["itens"] = {k: v for k, v in meta["itens"].items() if not k.endswith("-fonte.json")}
        (self.n1 / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
        self.assertEqual(self.roda(PARTES, "3").returncode, 1)
        (self.n1 / "meta.json").write_text("nao e json", encoding="utf-8")
        self.assertEqual(self.roda(PARTES, "3").returncode, 1)

    def test_o_prefixo_vem_do_kit_e_nao_do_codigo(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(prep.main(["--saida", str(self.n1), "--prefixo", "n1g"]), 0)
        self.pedido_ok()
        self.roda(PARTES, "3")
        self.assertIn("SINAL n1g (com ' n1g' no fim)", (self.n1 / "mensagem-3.txt").read_text(encoding="utf-8"))


class DiagSalvarTest(Base):
    def test_gera_o_pedido_com_a_fonte_entre_os_marcadores(self):
        r = self.roda(DIAG)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        texto = (self.n1 / "diagnostico-salvar.txt").read_text(encoding="utf-8")
        fonte = (self.n1 / "fonte-n1.txt").read_text(encoding="utf-8")
        self.assertIn("<<<TEXTO>>>\n" + fonte + "\n<<<FIM DO TEXTO>>>\n", texto)
        for passo in ("1) Abra", "2) Crie", "3) Adicione", "4) Espere 10 segundos", "5) Cole", "6) Responda"):
            self.assertIn(passo, texto)
        self.assertIn("não crie hook, e-mail, issue nem grave nada no GitHub", texto)
        self.assertIn("não aceite nem execute pesquisa na web", texto)

    def test_sem_fonte_bloqueia_e_nao_grava(self):
        (self.n1 / "fonte-n1.txt").unlink()
        r = self.roda(DIAG)
        self.assertEqual(r.returncode, 1)
        self.assertFalse((self.n1 / "diagnostico-salvar.txt").exists())
        (self.n1 / "fonte-n1.txt").write_text("", encoding="utf-8")
        self.assertEqual(self.roda(DIAG).returncode, 1)

    def test_nao_manda_o_comando_de_shell_para_a_zapia(self):
        self.roda(DIAG)
        texto = (self.n1 / "diagnostico-salvar.txt").read_text(encoding="utf-8")
        self.assertNotIn("bash ", texto)
        self.assertNotIn("curl", texto)


if __name__ == "__main__":
    unittest.main()
