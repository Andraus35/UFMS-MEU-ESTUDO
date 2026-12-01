"""BUSCA-RETIFICACAO (E73): a busca do edital avisa os trechos retificados pela nº 168, sem alterar o canônico nem a busca em si."""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import retificacoes_busca as rb  # noqa: E402
import search_edital as se  # noqa: E402

MAPA = {"p10-c01": ["E3"], "p13-c01": ["E8"], "p29-c01": ["E5"], "p46-c01": ["E7"]}  # chunk -> efeitos cujo texto antigo ele contém (leitura de 30/11/2026)


def cli(*a):
    return subprocess.run([sys.executable, str(ROOT / "scripts/search_edital.py"), *a], capture_output=True, text=True, timeout=60, cwd=ROOT)


class AvisosTests(unittest.TestCase):
    def test_cada_chunk_com_texto_retificado_recebe_o_aviso_certo_e_so_ele(self):
        achados = {}
        for f in sorted((ROOT / "edital/chunks").glob("*.md")):
            av = rb.avisos_do_texto(f.read_text(encoding="utf-8"), ROOT)
            if av:
                achados[f.stem] = [a["efeito"] for a in av]
        self.assertEqual(achados, MAPA)

    def test_todo_efeito_com_texto_antigo_cai_em_algum_chunk(self):  # se um "onde se lê" ficar partido entre chunks, este teste acusa
        m = json.loads((ROOT / "edital/retificacoes/manifest.json").read_text(encoding="utf-8"))
        com_antigo = {e["id"] for e in m["efeitos"] if e["onde_se_le"]}
        self.assertEqual(com_antigo, {x for v in MAPA.values() for x in v})
        self.assertEqual({e["id"] for e in m["efeitos"] if not e["onde_se_le"]}, {"E1", "E2", "E4", "E6"})  # limite: efeitos que só acrescentam não geram aviso

    def test_aviso_traz_texto_novo_pagina_fonte_e_status(self):
        a = rb.avisos_do_texto((ROOT / "edital/chunks/p29-c01.md").read_text(encoding="utf-8"), ROOT)[0]
        self.assertEqual((a["retificacao"], a["efeito"], a["pagina_da_retificacao"], a["afeta_estudo"]), ("RET-168", "E5", 4, True))
        self.assertIn("Código de Conduta Ética", a["texto_novo"])
        self.assertTrue((ROOT / a["fonte"]).is_file())
        self.assertIn("VERIFICADA", a["status"])  # PEND-02: adotada por revisão humana; o canônico segue imutável
        self.assertIn("IMUTÁVEL", a["status"])
        self.assertIn("não equivalência com o PDF oficial", a["status"])

    def test_texto_sem_trecho_retificado_nao_gera_aviso(self):
        self.assertEqual(rb.avisos_do_texto("Língua Portuguesa: interpretação de textos.", ROOT), [])
        self.assertEqual(rb.aviso_de_pagina("nada retificado aqui", ROOT), "")

    def test_manifesto_ilegivel_avisa_indisponivel_em_vez_de_calar(self):  # contraprova: silêncio seria afirmar que não há retificação
        with tempfile.TemporaryDirectory() as d:
            av = rb.avisos_do_texto("qualquer", d)
            self.assertEqual(av[0]["status"], "indisponivel")

    def test_anotar_percorre_estruturas_e_so_toca_chunks_do_canonico(self):
        r = [{"path": "edital/chunks/p29-c01.md", "x": 1}, {"path": "outra/coisa.md"}, {"aninhado": [{"path": "edital/chunks/p10-c01.md"}]}, "texto", 3]
        r0 = copy.deepcopy(r)
        out = rb.anotar(r, ROOT)
        self.assertEqual(out[0]["aviso_retificacao"][0]["efeito"], "E5")
        self.assertNotIn("aviso_retificacao", out[1])
        self.assertEqual(out[2]["aninhado"][0]["aviso_retificacao"][0]["efeito"], "E3")
        self.assertEqual((out[3], out[4]), ("texto", 3))
        for i in (0, 1):  # o resto do dict é preservado
            for k, v in r0[i].items():
                self.assertEqual(out[i][k], v)

    def test_chunk_inexistente_nao_quebra(self):
        self.assertEqual(rb.anotar({"path": "edital/chunks/nao_existe.md"}, ROOT), {"path": "edital/chunks/nao_existe.md"})


class BuscaTests(unittest.TestCase):
    def test_busca_textual_marca_o_resultado_retificado(self):
        d = json.loads(cli("Código de Ética Profissional", "--cargo", "523", "--area", "gerais", "--limit", "2").stdout)
        marcados = {r["chunk_id"]: [a["efeito"] for a in r["aviso_retificacao"]] for r in d if "aviso_retificacao" in r}
        self.assertEqual(marcados, {"p29-c01": ["E5"]})

    def test_busca_sem_trecho_retificado_nao_ganha_campo_novo(self):
        d = json.loads(cli("vagas código 523", "--limit", "2").stdout)
        self.assertTrue(d)
        self.assertFalse(any("aviso_retificacao" in r for r in d))

    def test_pagina_retificada_comeca_com_o_aviso_e_mantem_o_texto(self):
        r = cli("--page", "10")
        self.assertEqual(r.returncode, 0)
        self.assertTrue(r.stdout.startswith("[AVISO RETIFICAÇÃO RET-168 efeito E3"))
        self.assertIn(se.page_text(10).strip()[:200], r.stdout)

    def test_pagina_sem_retificacao_sai_identica_a_antes(self):
        r = cli("--page", "1")
        self.assertEqual(r.stdout, se.page_text(1) + "\n")

    def test_rota_estruturada_de_conteudo_marca_o_anexo_v(self):
        d = json.loads(cli("--conteudo-cargo", "523", "--area", "gerais").stdout)
        self.assertIn("E5", json.dumps(d, ensure_ascii=False))

    def test_flag_retificacoes_lista_os_oito_efeitos(self):
        d = json.loads(cli("--retificacoes").stdout)
        self.assertEqual([e["id"] for e in d["efeitos"]], [f"E{i}" for i in range(1, 9)])
        self.assertIn("VERIFICADA", d["status"])

    def test_o_canonico_e_os_chunks_continuam_intocados(self):
        for f in (ROOT / "edital/chunks").glob("*.md"):
            self.assertNotIn("aviso_retificacao", f.read_text(encoding="utf-8"))
        self.assertEqual([a["document_id"] for a in json.loads((ROOT / "edital/fontes_oficiais.json").read_text(encoding="utf-8"))["verified_amendments"]], ["RET-168"])


class StatusFailClosedTests(unittest.TestCase):
    """PEND-02: o status 'VERIFICADA' só aparece com a adoção íntegra no registro de fontes; qualquer dúvida volta ao status PENDENTE."""

    def raiz(self, mudar=None, registro_bruto=None):
        import shutil
        import tempfile
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        (tmp / "edital/retificacoes").mkdir(parents=True)
        shutil.copy2(ROOT / "edital/retificacoes/manifest.json", tmp / "edital/retificacoes/manifest.json")
        registro = json.loads((ROOT / "edital/fontes_oficiais.json").read_text(encoding="utf-8"))
        if mudar:
            mudar(registro)
        (tmp / "edital/fontes_oficiais.json").write_text(registro_bruto if registro_bruto is not None else json.dumps(registro, ensure_ascii=False), encoding="utf-8")
        return tmp

    def test_registro_integro_da_verificada(self):
        self.assertEqual(rb.status(self.raiz()), rb.STATUS_VERIFICADA)
        self.assertEqual(rb.status(ROOT), rb.STATUS_VERIFICADA)

    def test_qualquer_duvida_volta_ao_status_pendente(self):
        casos = {
            "sem adocao": lambda d: d.__setitem__("verified_amendments", []),
            "id diferente": lambda d: d["verified_amendments"][0].__setitem__("document_id", "RET-999"),
            "hash diferente": lambda d: d["verified_amendments"][0].__setitem__("sha256_verified_bytes", "0" * 64),
            "sem revisao humana": lambda d: d["verified_amendments"][0].__setitem__("human_review_before_normative_adoption", False),
            "equivalencia alegada": lambda d: d["verified_amendments"][0].__setitem__("remote_pdf_equivalence", "verified"),
            "canonico alterado": lambda d: d["verified_amendments"][0].__setitem__("canonical_unchanged", False),
            "lista com lixo": lambda d: d.__setitem__("verified_amendments", [None, 3, "x"]),
            "campo ausente": lambda d: d.pop("verified_amendments"),
        }
        for nome, mudar in casos.items():
            with self.subTest(caso=nome):
                self.assertEqual(rb.status(self.raiz(mudar)), rb.STATUS_PENDENTE)

    def test_registro_ilegivel_ou_ausente_volta_ao_pendente(self):
        self.assertEqual(rb.status(self.raiz(registro_bruto="{nao e json")), rb.STATUS_PENDENTE)
        self.assertEqual(rb.status(self.raiz(registro_bruto="[]")), rb.STATUS_PENDENTE)
        import tempfile
        self.assertEqual(rb.status(Path(tempfile.mkdtemp())), rb.STATUS_PENDENTE)

    def test_o_aviso_usa_o_status_do_registro(self):
        raiz = self.raiz(lambda d: d.__setitem__("verified_amendments", []))
        shutil_copy = __import__("shutil").copytree
        shutil_copy(ROOT / "edital/chunks", raiz / "edital/chunks")
        a = rb.avisos_do_texto((ROOT / "edital/chunks/p29-c01.md").read_text(encoding="utf-8"), raiz)[0]
        self.assertIn("NÃO incorporada", a["status"])
        self.assertIn("pendente", a["status"])


class DocumentoTests(unittest.TestCase):
    def test_e73_registra_o_que_cobre_e_o_que_nao_cobre(self):
        doc = (ROOT / "docs/governanca/E73_BUSCA_COM_RETIFICACAO.md").read_text(encoding="utf-8")
        for t in ("scripts/retificacoes_busca.py", "aviso_retificacao", "E1, E2, E4 e E6", "partido entre", "p10-c01", "p46-c01", "NÃO"):
            self.assertIn(t, doc, t)


if __name__ == "__main__":
    unittest.main()
