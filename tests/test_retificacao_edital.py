"""PP-11 (E72): a retificação nº 168 como fonte separada e verificável; o edital canônico e o registro de fontes ficam intocados."""
import copy
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import retificacao_edital as re_  # noqa: E402

MANIFESTO = json.loads((ROOT / "edital/retificacoes/manifest.json").read_text(encoding="utf-8"))
FONTES = json.loads((ROOT / "edital/fontes_oficiais.json").read_text(encoding="utf-8"))


class Copia(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.raiz = Path(self.tmp.name)
        shutil.copytree(ROOT / "edital/retificacoes", self.raiz / "edital/retificacoes")
        shutil.copy(ROOT / re_.CANONICO, self.raiz / re_.CANONICO)

    def manifesto(self, mut):
        m = copy.deepcopy(MANIFESTO)
        mut(m)
        (self.raiz / "edital/retificacoes/manifest.json").write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")


class VerificarTests(Copia):
    def test_copia_integra_passa(self):
        self.assertEqual(re_.verificar(self.raiz), [])

    def test_pagina_alterada_reprova_pelo_hash(self):  # contraprova
        p = self.raiz / "edital/retificacoes/RET-168/p02.txt"
        p.write_text(p.read_text(encoding="utf-8").replace("jurado", "juiz"), encoding="utf-8")
        f = re_.verificar(self.raiz)
        self.assertTrue(any("hash da página" in x for x in f), f)

    def test_pagina_ausente_reprova(self):
        (self.raiz / "edital/retificacoes/RET-168/p05.txt").unlink()
        self.assertTrue(any("página ausente" in x for x in re_.verificar(self.raiz)))

    def test_texto_novo_no_canonico_reprova(self):  # o canônico não pode ser "corrigido" em silêncio
        c = self.raiz / re_.CANONICO
        c.write_text(c.read_text(encoding="utf-8") + "\n" + "b) comprovar o efetivo exercício da função de jurado, nos termos da legislação aplicável;\n", encoding="utf-8")
        f = re_.verificar(self.raiz)
        self.assertTrue(any("já consta no canônico" in x for x in f), f)

    def test_texto_antigo_perdido_do_canonico_reprova(self):
        c = self.raiz / re_.CANONICO
        c.write_text(c.read_text(encoding="utf-8").replace("g) tiver maior idade.", "g) tiver maior idade (alterado)."), encoding="utf-8")
        self.assertTrue(any("texto antigo não consta" in x or "não confere" in x for x in re_.verificar(self.raiz)))

    def test_politica_e_equivalencia_nao_podem_ser_afrouxadas(self):
        self.manifesto(lambda m: m["politica"].update(auto_apply=True))
        self.assertTrue(any("auto_apply" in x for x in re_.verificar(self.raiz)))
        self.manifesto(lambda m: m["politica"].update(canonico_alterado=True))
        self.assertTrue(re_.verificar(self.raiz))
        self.manifesto(lambda m: m["pdf"].update(remote_pdf_equivalence="verified"))
        self.assertTrue(any("equivalência" in x for x in re_.verificar(self.raiz)))

    def test_efeito_removido_ou_adulterado_reprova(self):
        self.manifesto(lambda m: m["efeitos"].pop())
        self.assertTrue(any("diferem" in x for x in re_.verificar(self.raiz)))
        self.manifesto(lambda m: m["efeitos"][2].update(afeta_estudo=False))
        self.assertTrue(any("afeta_estudo" in x for x in re_.verificar(self.raiz)))
        self.manifesto(lambda m: m["efeitos"][4].update(texto_novo_no_consolidado=False))
        self.assertTrue(any("consolidado" in x for x in re_.verificar(self.raiz)))

    def test_manifesto_ausente_ou_invalido_reprova(self):
        (self.raiz / "edital/retificacoes/manifest.json").write_text("{", encoding="utf-8")
        self.assertIn("inválido", re_.verificar(self.raiz)[0])
        (self.raiz / "edital/retificacoes/manifest.json").unlink()
        self.assertTrue(re_.verificar(self.raiz))


class ConteudoTests(unittest.TestCase):
    def pagina(self, n):
        return (ROOT / f"edital/retificacoes/RET-168/p{n:02d}.txt").read_text(encoding="utf-8")

    def test_o_repositorio_real_passa(self):
        self.assertEqual(re_.verificar(ROOT), [])

    def test_seis_paginas_literais_com_os_trechos_das_mudancas_3_e_5(self):
        self.assertEqual((MANIFESTO["pdf"]["paginas"], len(MANIFESTO["paginas"])), (6, 6))
        p2 = re_.norm(self.pagina(2))
        for t in ("b) comprovar o efetivo exercício da função de jurado, nos termos da legislação aplicável;", "h) tiver maior idade."):
            self.assertIn(re_.norm(t), p2)
        p4 = re_.norm(self.pagina(4))
        self.assertIn(re_.norm("Código de Ética Profissional dos Servidores da UFMS (Resolução nº 426-Coun/UFMS"), p4)
        self.assertIn(re_.norm("Código de Conduta Ética dos Servidores da Fundação Universidade Federal de Mato Grosso do Sul (Resolução nº 496-COUN/UFMS"), p4)
        self.assertIn("EDITAL PROGEP/UFMS Nº 168", self.pagina(1))

    def test_so_o_desempate_e_o_anexo_v_afetam_o_estudo(self):
        self.assertEqual([e["id"] for e in MANIFESTO["efeitos"] if e["afeta_estudo"]], ["E3", "E5"])

    def test_todo_efeito_esta_no_consolidado_e_nenhum_no_canonico(self):
        for e in MANIFESTO["efeitos"]:
            self.assertTrue(e["texto_novo_no_consolidado"], e["id"])
            self.assertFalse(e["texto_novo_no_canonico"], e["id"])
            if e["onde_se_le"]:
                self.assertTrue(e["texto_antigo_no_canonico"], e["id"])  # o canônico ainda tem o texto antigo: a divergência é real

    def test_hashes_dos_pdfs_batem_com_a_leitura_de_29_11(self):  # E61 registrou os mesmos hashes de bytes
        self.assertEqual(MANIFESTO["pdf"]["sha256"], "9f4a9ab31c35f744f0caf63b899c7dece735762a82b4e5eaa2192d726550daec")
        self.assertEqual(MANIFESTO["consolidado_oficial"]["sha256"], "9cc5b39e5697c5695714ec6d819e6507daf835121ba078f27b9041aa198532ef")

    def test_equivalencia_remota_continua_nao_verificada(self):
        self.assertEqual(MANIFESTO["pdf"]["remote_pdf_equivalence"], "unverified")
        self.assertEqual(MANIFESTO["consolidado_oficial"]["remote_pdf_equivalence"], "unverified")


class CanonicoIntocadoTests(unittest.TestCase):
    def test_o_edital_canonico_mantem_o_hash_de_blob_registrado(self):
        b = (ROOT / re_.CANONICO).read_bytes()
        blob = hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
        self.assertEqual(blob, FONTES["canonical"]["source_git_blob_sha"])

    def test_o_registro_de_fontes_so_traz_a_adocao_com_revisao_humana(self):  # PEND-02 (01/12/2026): adotada depois da revisão dele de 30/11
        self.assertEqual([a["document_id"] for a in FONTES["verified_amendments"]], ["RET-168"])
        a = FONTES["verified_amendments"][0]
        self.assertIs(a["human_review_before_normative_adoption"], True)
        self.assertEqual((a["human_review"]["decision"], a["human_review"]["reviewed_on"]), ("aprovado", "2026-11-30"))
        self.assertEqual(a["remote_pdf_equivalence"], "unverified")
        self.assertFalse(FONTES["amendment_policy"]["auto_apply"])

    def test_o_canonico_ainda_traz_o_texto_antigo_da_resolucao_426_nos_chunks(self):
        self.assertIn("426", (ROOT / "edital/chunks/p29-c01.md").read_text(encoding="utf-8"))


class DocumentacaoTests(unittest.TestCase):
    def test_index_avisa_a_divergencia(self):
        idx = (ROOT / "edital/INDEX.md").read_text(encoding="utf-8")
        for t in ("edital/retificacoes/", "fonte separada", "imutável", "avise"):
            self.assertIn(t, idx, t)

    def test_e72_registra_limites_e_divergencias(self):
        doc = (ROOT / "docs/governanca/E72_INCORPORACAO_RETIFICACAO_168.md").read_text(encoding="utf-8")
        for t in ("scripts/retificacao_edital.py", "fonte SEPARADA", "ALERTA-DOC-01", "341", "NÃO é um diff completo", "revisão humana", "unverified"):
            self.assertIn(t, doc, t)


if __name__ == "__main__":
    unittest.main()
