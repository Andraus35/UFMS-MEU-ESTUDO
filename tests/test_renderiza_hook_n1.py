import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import renderiza_hook_n1 as rh  # noqa: E402
import zapia_n1_prep as prep  # noqa: E402


def kit(d: Path) -> dict:
    """Mesmo caminho do `preparar`: o texto do hook que ele grava é a referência."""
    prep.main(["--saida", str(d)])
    return json.loads((d / "meta.json").read_text(encoding="utf-8"))


class RenderizaHookN1Tests(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.d, True)

    def test_igual_ao_texto_gravado_pelo_preparar(self):
        meta = kit(self.d)
        self.assertEqual(rh.renderizar(meta), (self.d / "instrucao-hook-notebook.txt").read_text(encoding="utf-8"))

    def test_cli_nao_altera_o_kit(self):
        kit(self.d)
        antes = {p.name: p.read_bytes() for p in self.d.iterdir()}
        self.assertEqual(rh.main(["--meta", str(self.d / "meta.json"), "--saida", str(self.d.parent / (self.d.name + ".out"))]), 0)
        self.addCleanup((self.d.parent / (self.d.name + ".out")).unlink)
        self.assertEqual(antes, {p.name: p.read_bytes() for p in self.d.iterdir()})

    def test_meta_sem_itens_e_recusado(self):
        with self.assertRaises(ValueError):
            rh.renderizar({"fonte_nome": "x", "itens": {}})

    def test_hash_invalido_e_recusado(self):
        with self.assertRaises(ValueError):
            rh.renderizar({"fonte_nome": "Fonte", "itens": {"n1-a.json": {"hash_corpo": "zz"}}})

    def test_cli_falha_com_meta_ausente(self):
        self.assertEqual(rh.main(["--meta", str(self.d / "nao_existe.json")]), 1)


if __name__ == "__main__":
    unittest.main()
