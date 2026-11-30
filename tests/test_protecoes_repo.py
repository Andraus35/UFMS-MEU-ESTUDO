"""PP-16 (E76): leitura e avaliação das proteções do repositório no GitHub. Offline: o instantâneo gravado e respostas simuladas de `gh api`; nada toca a rede."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import protecoes_repo as pr  # noqa: E402

SNAP = json.loads((ROOT / pr.PADRAO).read_text(encoding="utf-8"))
CODEOWNERS = (ROOT / ".github/CODEOWNERS").read_text(encoding="utf-8")


class AvaliarTests(unittest.TestCase):
    def falhas(self, mut):
        s = copy.deepcopy(SNAP)
        mut(s)
        return pr.avaliar(s, CODEOWNERS)[0]

    def test_o_instantaneo_gravado_passa_e_traz_as_lacunas_dele(self):
        f, lac = pr.avaliar(SNAP, CODEOWNERS)
        self.assertEqual(f, [])
        self.assertEqual(len(lac), 3)
        self.assertTrue(any("Code Owners" in l and "NÃO é exigida" in l for l in lac))  # a verdade incômoda fica registrada, não escondida

    def test_cada_regra_da_politica_reprova_quando_quebrada(self):  # contraprovas
        casos = [
            (lambda s: s["main"].update(checks_obrigatorios=[]), "validate"),
            (lambda s: s["main"].update(branch_atualizado_exigido=False), "atualizado"),
            (lambda s: s["main"].update(force_push=True), "force push"),
            (lambda s: s["main"].update(force_push=None), "force push"),  # não lido não vale como ok
            (lambda s: s["main"].update(exclusao=True), "exclusão"),
            (lambda s: s["main"].update(vale_para_administradores=False), "administradores"),
            (lambda s: s["main"].update(conversas_resolvidas=False), "conversas"),
            (lambda s: s["seguranca"].update(secret_scanning="disabled"), "secret scanning"),
            (lambda s: s["seguranca"].update(push_protection="disabled"), "push protection"),
            (lambda s: s.update(codeowners_erros=2), "CODEOWNERS tem erro"),
            (lambda s: s.update(codeowners_erros=None), "CODEOWNERS tem erro"),
        ]
        for mut, trecho in casos:
            f = self.falhas(mut)
            self.assertTrue(any(trecho in x for x in f), (trecho, f))

    def test_main_sem_protecao_reprova(self):
        f, _ = pr.avaliar({"main": {}, "seguranca": {}}, CODEOWNERS)
        self.assertEqual(len(f), 1)
        self.assertIn("main não está protegida", f[0])

    def test_lacunas_somem_quando_ele_liga_e_nao_reprovam_quando_ligadas_ou_nao(self):
        s = copy.deepcopy(SNAP)
        s["main"].update(revisao_code_owners_exigida=True, aprovacoes_exigidas=1)
        s["seguranca"]["dependabot_security_updates"] = "enabled"
        f, lac = pr.avaliar(s, CODEOWNERS)
        self.assertEqual((f, lac), ([], []))

    def test_codeowners_precisa_cobrir_o_contrato(self):
        self.assertEqual(pr.codeowners_cobre(CODEOWNERS), [])
        sem_claude = "\n".join(l for l in CODEOWNERS.splitlines() if not l.startswith("/.claude/"))
        self.assertEqual(pr.codeowners_cobre(sem_claude), ["/.claude/"])
        self.assertIn("/.claude/", [x for x in pr.CONTRATO])
        f, _ = pr.avaliar(SNAP, sem_claude)
        self.assertTrue(any("não cobre /.claude/" in x for x in f))
        self.assertEqual(pr.codeowners_cobre("# só comentário\n/AGENTS.md\n"), list(pr.CONTRATO))  # linha sem dono não conta (e comentário não é linha)
        self.assertEqual(pr.codeowners_cobre("# c\n/AGENTS.md @dono\n"), ["/PRODUCT.md", "/agents/", "/.claude/", "/.github/"])


class LerTests(unittest.TestCase):
    def fake(self, args):
        a = args[0]
        if a.endswith("/branches/main/protection"):
            return {"required_status_checks": {"strict": True, "contexts": ["validate"]}, "enforce_admins": {"enabled": True}, "allow_force_pushes": {"enabled": False},
                    "allow_deletions": {"enabled": False}, "required_conversation_resolution": {"enabled": True},
                    "required_pull_request_reviews": {"required_approving_review_count": 0, "require_code_owner_reviews": False}, "url": "https://x/segredo"}
        if a.endswith("/rulesets"):
            return []
        if a.endswith("/codeowners/errors"):
            return {"errors": []}
        return {"visibility": "public", "owner": {"login": "alguem"}, "security_and_analysis": {"secret_scanning": {"status": "enabled"}, "secret_scanning_push_protection": {"status": "enabled"},
                                                                                              "dependabot_security_updates": {"status": "disabled"}}}

    def test_ler_devolve_so_os_campos_da_politica(self):
        s = pr.ler("o/r", self.fake)
        self.assertEqual(set(s), {"lido_em", "repo", "visibilidade", "main", "seguranca", "rulesets", "rulesets_detalhe", "codeowners_erros"})
        self.assertEqual(pr.avaliar(s, CODEOWNERS)[0], [])
        self.assertNotIn("segredo", json.dumps(s))  # nada além do necessário
        self.assertNotIn("alguem", json.dumps(s))

    def test_protecao_ausente_vira_main_sem_checks_e_reprova(self):
        def sem(args):
            r = self.fake(args)
            return {} if args[0].endswith("/protection") else r
        s = pr.ler("o/r", sem)
        self.assertTrue(pr.avaliar(s, CODEOWNERS)[0])

    def test_so_usa_leitura_get(self):
        fonte = (ROOT / "scripts/protecoes_repo.py").read_text(encoding="utf-8")
        for proibido in ("-X", "--method", "-f ", "-F ", "PUT", "PATCH", "DELETE", "POST", "GH_TOKEN", "shell=True"):
            self.assertNotIn(proibido, fonte.replace("--method-", ""), proibido)


APOS = json.loads((ROOT / "docs/governanca/E76_LEITURA_20261130_APOS_SETTINGS.json").read_text(encoding="utf-8"))


class RulesetTests(unittest.TestCase):
    """Releitura de 30/11/2026 depois que ele ligou o Dependabot e a revisão de Code Owners por ruleset (com bypass para o admin)."""

    def test_depois_do_ato_dele_resta_so_a_lacuna_das_aprovacoes(self):
        f, lac = pr.avaliar(APOS, CODEOWNERS)
        self.assertEqual(f, [])
        self.assertEqual(len(lac), 1)
        self.assertIn("nenhuma aprovação de PR", lac[0])
        self.assertTrue(pr.code_owners_exigido(APOS))
        self.assertEqual(APOS["seguranca"]["dependabot_security_updates"], "enabled")

    def test_o_ruleset_lido_tem_o_bypass_e_a_regra_certa(self):
        r = APOS["rulesets_detalhe"][0]
        self.assertEqual((r["nome"], r["enforcement"], r["branch_padrao"], r["code_owners_review"]), ("codeowners-main", "active", True, True))
        self.assertEqual(r["bypass"], ["RepositoryRole:5:pull_request"])  # papel Admin, só em PR

    def test_ruleset_inativo_ou_de_outra_branch_nao_vale_como_exigencia(self):  # contraprova
        for mut in (lambda r: r.update(enforcement="disabled"), lambda r: r.update(branch_padrao=False), lambda r: r.update(code_owners_review=False), lambda r: r.update(alvo="tag")):
            s = copy.deepcopy(APOS)
            mut(s["rulesets_detalhe"][0])
            self.assertFalse(pr.code_owners_exigido(s))
            self.assertTrue(any("Code Owners" in l for l in pr.avaliar(s, CODEOWNERS)[1]))

    def test_snapshot_antigo_continua_com_as_tres_lacunas(self):
        self.assertFalse(pr.code_owners_exigido(SNAP))
        self.assertEqual(len(pr.avaliar(SNAP, CODEOWNERS)[1]), 3)

    def test_aprovacao_exigida_pelo_ruleset_remove_a_lacuna(self):
        s = copy.deepcopy(APOS)
        s["rulesets_detalhe"][0]["aprovacoes_exigidas"] = 1
        self.assertEqual(pr.avaliar(s, CODEOWNERS)[1], [])

    def test_rulesets_detalhe_le_regra_e_bypass_da_api(self):
        def api(args):
            if args[0].endswith("/rulesets"):
                return [{"id": 7}]
            return {"name": "x", "enforcement": "active", "target": "branch", "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"]}},
                    "bypass_actors": [{"actor_type": "RepositoryRole", "actor_id": 5, "bypass_mode": "pull_request"}],
                    "rules": [{"type": "pull_request", "parameters": {"require_code_owner_review": True, "required_approving_review_count": 0}}], "sensivel": "nao sair"}
        d = pr.rulesets_detalhe("o/r", api)
        self.assertEqual(d[0]["bypass"], ["RepositoryRole:5:pull_request"])
        self.assertTrue(d[0]["code_owners_review"] and d[0]["branch_padrao"])
        self.assertNotIn("nao sair", json.dumps(d))


class CliTests(unittest.TestCase):
    def cli(self, *a):
        return subprocess.run([sys.executable, str(ROOT / "scripts/protecoes_repo.py"), *a], capture_output=True, text=True, timeout=30)

    def test_check_do_instantaneo_real_sai_0_e_lista_lacunas(self):
        r = self.cli("--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("LACUNA", r.stdout)
        self.assertIn("lido em 2026-11-30", r.stdout)

    def test_check_de_instantaneo_ruim_sai_2(self):
        s = copy.deepcopy(SNAP)
        s["main"]["force_push"] = True
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            p.write_text(json.dumps(s), encoding="utf-8")
            r = self.cli("--check", "--arquivo", str(p))
        self.assertEqual(r.returncode, 2)
        self.assertIn("FALHA a main aceita force push", r.stdout)

    def test_arquivo_ilegivel_sai_1(self):
        self.assertEqual(self.cli("--check", "--arquivo", "/nao/existe.json").returncode, 1)


class DocumentoTests(unittest.TestCase):
    def test_e76_registra_leitura_lacunas_e_limites(self):
        doc = (ROOT / "docs/governanca/E76_PROTECOES_DO_REPOSITORIO.md").read_text(encoding="utf-8")
        for trecho in ("30/11/2026", "scripts/protecoes_repo.py", "E76_LEITURA_20261130.json", "Code Owners", "NÃO é exigida", "Dependabot", "Não verificado", "Actions",
                       "E76_LEITURA_20261130_APOS_SETTINGS.json", "16:44", "ruleset", "28408796", "bypass"):
            self.assertIn(trecho, doc, trecho)


if __name__ == "__main__":
    unittest.main()
