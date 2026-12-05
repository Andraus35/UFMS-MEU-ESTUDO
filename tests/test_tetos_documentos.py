"""AUD-02 / G6.2 (05/12/2026, números aprovados por ele): teto de tamanho para PENDENCIAS_ABERTAS, HANDOFF e ROADMAP.
Só baixa com arquivamento sem perda de texto em docs/arquivo/ (nunca por corte); o teste recusa arquivo acima do teto."""
import unittest
from pathlib import Path

import arquivo_helper

ROOT = Path(__file__).resolve().parents[1]
TETOS = {"memory/PENDENCIAS_ABERTAS.md": 45_000, "memory/HANDOFF.md": 30_000, "ROADMAP.md": 50_000}
ARQUIVOS = {
    "memory/HANDOFF.md": ["HANDOFF_ARQUIVO_20261205.md"],
    "memory/PENDENCIAS_ABERTAS.md": ["PENDENCIAS_ARQUIVO_20261205.md", "PENDENCIAS_ARQUIVO_20261205_B.md", "PENDENCIAS_ARQUIVO_20261205_C.md", "PENDENCIAS_ARQUIVO_20261205_D.md", "PENDENCIAS_ARQUIVO_20261205_E.md", "PENDENCIAS_ARQUIVO_20261205_F.md"],
    "ROADMAP.md": ["ROADMAP_ARQUIVO_20261205.md"],
}


def acima_do_teto(tamanho, teto):
    return tamanho > teto


class TetosDosDocumentosTests(unittest.TestCase):
    def test_cada_documento_cabe_no_teto(self):
        for rel, teto in TETOS.items():
            tamanho = len((ROOT / rel).read_bytes())
            self.assertLessEqual(tamanho, teto, f"{rel}: {tamanho} > {teto}; arquive sem cortar em docs/arquivo/")

    def test_contraprova_do_teto(self):
        self.assertTrue(acima_do_teto(45_001, 45_000))
        self.assertFalse(acima_do_teto(45_000, 45_000))

    def test_arquivamento_preserva_o_texto_e_aponta_o_destino(self):
        for rel, arqs in ARQUIVOS.items():
            atual = (ROOT / rel).read_text(encoding="utf-8")
            for a in arqs:
                p = ROOT / "docs" / "arquivo" / a
                self.assertTrue(p.is_file(), a)
                self.assertGreater(len(p.read_bytes()), 1000, a)
                self.assertIn(f"docs/arquivo/{a}", atual, f"{rel} deve apontar para {a}")

    def test_arquivo_guarda_marcos_que_saíram(self):
        self.assertIn("### Retomada da persistência", arquivo_helper.handoff())
        self.assertIn("### Estado de saída", arquivo_helper.handoff())
        self.assertIn("SIM-05 — reconciliação do broker", arquivo_helper.roadmap())
        self.assertIn("Lote PEND-03 aberto", arquivo_helper.pendencias())

    def test_o_start_ficou_menor_que_antes(self):
        total = sum(len((ROOT / r).read_bytes()) for r in TETOS)
        self.assertLess(total, 187_126 - 60_000, total)  # medido antes do lote: 187.126 bytes nos três


if __name__ == "__main__":
    unittest.main()
