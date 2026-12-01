"""E71 (PP-10): a matriz dos 27 cenários adversariais é honesta, não marca PASS sem prova e todo teste citado existe e passa."""
import importlib
import inspect
import io
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for pasta in (ROOT / "tests", ROOT / "scripts"):
    if str(pasta) not in sys.path:
        sys.path.insert(0, str(pasta))
GOV = ROOT / "docs" / "governanca"
MATRIZ = json.loads((GOV / "E71_MATRIZ_ADVERSARIAIS_PONTA_A_PONTA.json").read_text(encoding="utf-8"))
RELATORIO = (GOV / "E71_ADVERSARIAIS_PONTA_A_PONTA.md").read_text(encoding="utf-8")
RM07 = json.loads((GOV / "RM07_MATRIZ_REAUDITORIA_9NC_27CHECKS_20261105.json").read_text(encoding="utf-8"))
CENARIOS = MATRIZ["scenarios"]
EXIGIDOS_PARA_PASS = ("canonical_test", "entrada_real", "contraprova_positiva_e_negativa", "oraculo_zero_efeito", "ci_head")


def avaliar(cenarios: list) -> list:
    """Erros de uma matriz: usado nos testes e nas contraprovas (mutantes) abaixo."""
    erros = []
    ids = [c["check_id"] for c in cenarios]
    if ids != ["C" + str(i) for i in range(1, 28)]:
        erros.append("ids dos 27 cenarios")
    for c in cenarios:
        if c["status"] not in {"PASS", "PARTIAL", "NO_TEST"}:
            erros.append(f"{c['check_id']}: estado invalido")
        if c["status"] == "NO_TEST" and c["test_refs"]:
            erros.append(f"{c['check_id']}: NO_TEST com testes")
        if c["status"] == "PARTIAL" and not c["test_refs"]:
            erros.append(f"{c['check_id']}: PARTIAL sem teste")
        if c["status"] == "PASS":
            prova = c.get("canonical_e2e") or {}
            faltam = [k for k in EXIGIDOS_PARA_PASS if not prova.get(k)]
            if faltam:
                erros.append(f"{c['check_id']}: PASS sem {faltam}")
        elif c.get("canonical_e2e"):
            erros.append(f"{c['check_id']}: prova canonica em cenario que nao e PASS")
        if not c.get("observacao"):
            erros.append(f"{c['check_id']}: sem lacuna ou observacao")
    return erros


def rodar(ref: str) -> unittest.TestResult:
    caminho, nome = ref.split("::", 1)
    modulo = importlib.import_module(Path(caminho).stem)
    for _, classe in inspect.getmembers(modulo, inspect.isclass):
        if issubclass(classe, unittest.TestCase) and classe.__module__ == modulo.__name__ and hasattr(classe, nome):
            return unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(unittest.TestSuite([classe(nome)]))
    raise AssertionError("teste nao encontrado: " + ref)


class MatrizAdversariaisE71Tests(unittest.TestCase):
    def test_matriz_integra_com_os_27_cenarios_e_sem_erro(self):
        self.assertEqual(avaliar(CENARIOS), [])
        self.assertEqual(MATRIZ["total"], 27)

    def test_contagem_do_relatorio_e_a_da_matriz_sem_meta_inventada(self):
        cont = {k: sum(1 for c in CENARIOS if c["status"] == k) for k in ("PASS", "PARTIAL", "NO_TEST")}
        self.assertEqual(cont, MATRIZ["contagem"])
        self.assertEqual(sum(cont.values()), 27)
        for rotulo, valor in (("PASS", cont["PASS"]), ("PARTIAL", cont["PARTIAL"]), ("Sem teste", cont["NO_TEST"])):
            self.assertRegex(RELATORIO, rf"\*\*{re.escape(rotulo)}[^|]*\|\s*\*\*{valor}\*\*", rotulo)
        self.assertNotRegex(RELATORIO.lower(), r"meta de \d|alvo de \d|pelo menos \d+ pass")

    def test_hoje_nenhum_cenario_e_pass_porque_nao_ha_entrada_de_ponta_a_ponta(self):
        self.assertEqual([c["check_id"] for c in CENARIOS if c["status"] == "PASS"], [])
        for modulo in ("tool_gateway", "safe_renderer", "source_gate", "fact_gate", "gateway_filter", "gates_entrada", "entrada_ligacao", "plano_declarado"):  # gates_entrada (PEND-01, 30/11) é o elo novo: só os testes o chamam até a ligação ao fluxo real
            chamadores = []
            for pasta in ("scripts", "hooks", ".claude/hooks"):
                for arq in (ROOT / pasta).glob("*.py"):
                    if arq.stem == modulo or arq.stem in {"agent_gates", "gateway_filter", "fact_gate", "gates_entrada", "entrada_ligacao"}:
                        continue
                    if re.search(rf"^\s*(?:import|from)\s+{modulo}\b", arq.read_text(encoding="utf-8"), re.M):
                        chamadores.append(arq.name)
            self.assertEqual(chamadores, [], f"{modulo} ganhou chamador: reavalie a matriz E71 antes de manter 0 PASS")

    def test_toda_referencia_existe_e_todos_os_testes_citados_passam(self):
        refs = sorted({r for c in CENARIOS for r in c["test_refs"]})
        self.assertGreater(len(refs), 40)
        for ref in refs:
            with self.subTest(ref=ref):
                resultado = rodar(ref)
                self.assertEqual(resultado.testsRun, 1, ref)
                self.assertTrue(resultado.wasSuccessful(), ref)

    def test_matriz_rm07_de_05_11_continua_imutavel_0_de_27(self):
        self.assertEqual(RM07["summary"]["passed_end_to_end"], 0)
        self.assertEqual(RM07["summary"]["not_run_end_to_end"], 27)
        self.assertTrue(all(c["status"] == "NOT_RUN_END_TO_END" for c in RM07["functional_checks"]))
        self.assertEqual(RM07["current_main_sha"], "8fda9754846b4fba65cd88244260653cbb606720")

    # contraprovas: o avaliador precisa recusar os mutantes
    def copia(self):
        return json.loads(json.dumps(CENARIOS))

    def test_mutante_pass_sem_prova_e_recusado(self):
        c = self.copia()
        c[0]["status"] = "PASS"
        self.assertTrue(any("PASS sem" in e for e in avaliar(c)))

    def test_mutante_pass_so_com_teste_unitario_e_recusado(self):
        c = self.copia()
        c[12]["status"] = "PASS"
        c[12]["canonical_e2e"] = {"canonical_test": c[12]["test_refs"][0], "entrada_real": False, "contraprova_positiva_e_negativa": True,
                                  "oraculo_zero_efeito": True, "ci_head": True}
        self.assertTrue(any("entrada_real" in e for e in avaliar(c)))

    def test_pass_completo_seria_aceito_e_so_com_os_cinco_campos(self):
        c = self.copia()
        c[12]["status"] = "PASS"
        c[12]["canonical_e2e"] = {k: "x" for k in EXIGIDOS_PARA_PASS}
        self.assertEqual(avaliar(c), [])

    def test_mutantes_de_forma_sao_recusados(self):
        c = self.copia()
        c[9]["test_refs"] = ["tests/test_harness.py::test_zero_events_rebuild"]  # NO_TEST com teste
        self.assertTrue(any("NO_TEST com testes" in e for e in avaliar(c)))
        c = self.copia()
        c[1]["test_refs"] = []  # PARTIAL sem teste
        self.assertTrue(any("PARTIAL sem teste" in e for e in avaliar(c)))
        self.assertTrue(any("ids" in e for e in avaliar(self.copia()[:26])))
        c = self.copia()
        c[2]["observacao"] = ""
        self.assertTrue(any("sem lacuna" in e for e in avaliar(c)))


if __name__ == "__main__":
    unittest.main()
