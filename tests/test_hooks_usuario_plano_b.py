"""E84 (30/11/2026): plano B dos hooks (hooks de usuário derivados do .claude/settings.json). HOME temporário: nada toca o ~/.claude real."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "hooks_usuario_plano_b.py"
sys.path.insert(0, str(ROOT / "scripts"))
import hooks_usuario_plano_b as pb  # noqa: E402

PROJETO = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))


def rodar(home, *args):
    return subprocess.run([sys.executable, str(SCRIPT), "--home", str(home), "--repo", str(ROOT), *args], capture_output=True, text=True, timeout=30)


class DerivacaoTest(unittest.TestCase):
    def test_cada_hook_do_projeto_vira_um_hook_de_usuario_com_o_mesmo_tempo_e_evento(self):
        d = pb.derivar(PROJETO, ROOT)
        self.assertEqual(set(d), set(PROJETO["hooks"]))
        for ev, grupos in PROJETO["hooks"].items():
            self.assertEqual(len(d[ev]), len(grupos))
            for g, g2 in zip(grupos, d[ev]):
                self.assertEqual(g.get("matcher"), g2.get("matcher"))
                self.assertEqual([h["timeout"] for h in g["hooks"]], [h["timeout"] for h in g2["hooks"]])

    def test_so_age_fora_do_repositorio_e_fixa_a_raiz(self):
        for gs in pb.derivar(PROJETO, ROOT).values():
            for g in gs:
                for h in g["hooks"]:
                    c = h["command"]
                    self.assertTrue(c.startswith(f'case "$PWD" in {ROOT}|{ROOT}/*) exit 0;; esac;'), c)
                    self.assertIn('CLAUDE_PROJECT_DIR="$R"', c)
                    self.assertNotIn("$CLAUDE_PROJECT_DIR", c.replace('CLAUDE_PROJECT_DIR="$R"', ""))  # nenhuma referência à variável do projeto

    def test_comando_em_silencio_com_a_pasta_dentro_do_repositorio_e_ativo_fora(self):  # contraprova do filtro de pasta
        c = pb.derivar(PROJETO, ROOT)["SessionStart"][0]["hooks"][1]["command"]  # hook do canal (--resumo)
        dentro = subprocess.run(["sh", "-c", c], cwd=ROOT, capture_output=True, text=True, input="{}")
        fora = subprocess.run(["sh", "-c", c], cwd="/tmp", capture_output=True, text=True, input="{}")
        self.assertEqual((dentro.returncode, dentro.stdout), (0, ""))
        self.assertEqual(fora.returncode, 0)
        self.assertIn("REGRA DO PROPRIETÁRIO", fora.stdout)

    def test_o_estado_instalado_na_sessao_e_o_derivado_quando_existe(self):
        real = Path.home() / ".claude" / "settings.json"
        try:
            instalado = bool(pb._ours_only(json.loads(real.read_text(encoding="utf-8"))))
        except (OSError, ValueError):
            instalado = False
        if not instalado:
            self.skipTest("plano B não instalado neste container")
        self.assertEqual(rodar(Path.home(), "--check").returncode, 0)


class AplicacaoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        (self.home / ".claude").mkdir()
        self.cfg = self.home / ".claude" / "settings.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_dry_run_e_o_padrao_e_nao_escreve(self):
        r = rodar(self.home)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("DRY-RUN", r.stdout)
        self.assertFalse(self.cfg.exists())

    def test_apply_grava_so_hooks_preserva_permissoes_e_faz_copia(self):
        self.cfg.write_text(json.dumps({"permissions": {"allow": ["Skill"]}, "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo meu"}]}]}}), encoding="utf-8")
        r = rodar(self.home, "--apply")
        self.assertEqual(r.returncode, 0, r.stderr)
        novo = json.loads(self.cfg.read_text(encoding="utf-8"))
        self.assertEqual(novo["permissions"], {"allow": ["Skill"]})
        self.assertIn("echo meu", json.dumps(novo["hooks"]["Stop"]))  # o hook do usuário que já existia continua
        self.assertEqual(len(list(self.cfg.parent.glob("settings.json.bak-*"))), 1)
        self.assertEqual(rodar(self.home, "--check").returncode, 0)

    def test_apply_duas_vezes_nao_duplica(self):
        rodar(self.home, "--apply")
        antes = self.cfg.read_text(encoding="utf-8")
        r = rodar(self.home, "--apply")
        self.assertIn("Nada a mudar", r.stdout)
        self.assertEqual(self.cfg.read_text(encoding="utf-8"), antes)

    def test_uninstall_remove_so_o_que_e_deste_plano(self):
        self.cfg.write_text(json.dumps({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo meu"}]}]}}), encoding="utf-8")
        rodar(self.home, "--apply")
        rodar(self.home, "--uninstall")
        depois = json.loads(self.cfg.read_text(encoding="utf-8"))
        self.assertEqual(depois, {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo meu"}]}]}})

    def test_json_invalido_recusa_e_nao_escreve(self):  # contraprova
        self.cfg.write_text("{quebrado", encoding="utf-8")
        r = rodar(self.home, "--apply")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(self.cfg.read_text(encoding="utf-8"), "{quebrado")
        self.assertEqual(list(self.cfg.parent.glob("settings.json.bak-*")), [])

    def test_check_sem_instalacao_falha(self):  # contraprova
        self.assertEqual(rodar(self.home, "--check").returncode, 1)

    def test_help_nunca_escreve(self):  # o --help de outro instalador instalou sem querer (30/11/2026)
        r = subprocess.run([sys.executable, str(SCRIPT), "--help", "--home", str(self.home)], capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0)
        self.assertFalse(self.cfg.exists())


if __name__ == "__main__":
    unittest.main()
