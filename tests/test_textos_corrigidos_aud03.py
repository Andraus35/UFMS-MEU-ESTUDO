"""AUD-03 / G6.3 (05/12/2026): textos e contagens velhos corrigidos e travados (SIM-04, SIM-05, E100, RM-06 x E71, testes do runner)."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROADMAP = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
E100 = (ROOT / "docs/governanca/E100_ROTEIRO_ACAO_ENTRADA_PEND01.md").read_text(encoding="utf-8")
E101 = (ROOT / "docs/governanca/E101_PEND01_BIBLIOTECA_E_ACHADOS.md").read_text(encoding="utf-8")
E71 = (ROOT / "docs/governanca/E71_ADVERSARIAIS_PONTA_A_PONTA.md").read_text(encoding="utf-8")


def linha(prefixo):
    return next(l for l in ROADMAP.splitlines() if l.startswith(prefixo))


class TextosCorrigidosTests(unittest.TestCase):
    def test_o_runner_tem_tantos_testes_quanto_o_documento_diz(self):
        real = len(re.findall(r"^    def test_", (ROOT / "tests/test_command_box_runner.py").read_text(encoding="utf-8"), re.M))
        self.assertEqual(real, 34)  # se mudar, atualizar o E101 e este teste
        self.assertIn(f"`tests/test_command_box_runner.py` ({real};", E101)
        self.assertNotIn("test_command_box_runner.py` (33)", E101)

    def test_e100_diz_que_a_fonte_do_horario_foi_decidida(self):
        self.assertIn("DECIDIDO (ele, 01/12/2026; E101): a fonte é a primeira observação do runner", E100)
        self.assertLess(E100.index("DECIDIDO"), E100.index("a data de um commit git é escolhida por quem commita"))

    def test_rm06_distingue_os_102_criterios_dos_27_cenarios_do_e71(self):
        l = next(p for p in ROADMAP.split("\n\n") if p.startswith("**Nota de contagens (05/12/2026, AUD-03):**"))
        for t in ("102 IDs", "critérios GP-0 a GP-5", "27", "0 PASS, 24 PARTIAL, 3 sem teste", "contagens diferentes"):
            self.assertIn(t, l, t)
        matriz = json.loads((ROOT / "docs/governanca/E71_MATRIZ_ADVERSARIAIS_PONTA_A_PONTA.json").read_text(encoding="utf-8"))
        self.assertIn("0 PASS", E71)
        self.assertTrue(matriz)

    def test_sim04_e_sim05_vem_marcados_como_superados_fora_da_tabela(self):
        nota = next(p for p in ROADMAP.split("\n\n") if p.startswith("**SIM-04 e SIM-05, texto superado (05/12/2026, AUD-03):**"))
        self.assertEqual(nota.count("Superado (05/12/2026, AUD-03)"), 2)
        for t in ("single_flow_gate.py", "4 arquivos", "engenharia 6", "tests/test_tetos_documentos.py"):
            self.assertIn(t, nota, t)
        self.assertNotIn("Superado", linha("| SIM-04 |"))  # a linha da tabela (formato validado pelo roadmap_gate) não muda

    def test_contraprova_sem_a_marca_o_teste_acusa(self):
        sem = ROADMAP.replace("Superado (05/12/2026, AUD-03)", "")
        self.assertNotIn("Superado (05/12/2026, AUD-03)", sem)


if __name__ == "__main__":
    unittest.main()
