"""Contraprovas do registro de proveniência: integridade, anomalia e falha segura."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from validate_fontes_oficiais import validate, _official_url

class FontesOficiaisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry=json.loads(
            (ROOT/"edital/fontes_oficiais.json").read_text(encoding="utf-8"))

    def _mutate(self,change):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            (root/"edital").mkdir()
            (root/"edital/manifest.json").symlink_to(ROOT/"edital/manifest.json")
            (root/"edital/retificacoes").symlink_to(ROOT/"edital/retificacoes")  # PEND-02: a retificação adotada precisa do PDF e do manifesto da fonte separada
            (root/"EDITAL_UFMS_152_2026.md").symlink_to(
                ROOT/"EDITAL_UFMS_152_2026.md")
            data=copy.deepcopy(self.registry)
            change(data)
            (root/"edital/fontes_oficiais.json").write_text(
                json.dumps(data,ensure_ascii=False),encoding="utf-8")
            return validate(root)

    def test_fonte_original_e_alerta_presentes(self):
        obs,amendments,alerts=validate(ROOT)
        self.assertEqual((obs,amendments,alerts),(2,1,1))  # PEND-02 (01/12/2026): a retificação nº 168 foi adotada; o alerta cronológico segue aberto
        self.assertEqual(self.registry["open_alerts"][0]["appeal_date_text"],
                         "11 e 12/01/2027")
        self.assertEqual(self.registry["open_alerts"][0]["result_date_text"],
                         "10/02/2027")
        self.assertFalse(self.registry["amendment_policy"]["auto_apply"])

    def test_nao_confunde_documento_local_com_remoto(self):
        rec=self.registry["publication_observations"][0]
        self.assertEqual(rec["remote_pdf_equivalence"],"unverified")
        self.assertIsNone(rec["download_bytes_sha256"])
        self.assertFalse(rec["verified_amendment_found"])

    def test_proibe_importacao_automatica(self):
        with self.assertRaisesRegex(ValueError,"automática"):
            self._mutate(lambda d:d["amendment_policy"].__setitem__(
                "auto_apply",True))

    def test_mudanca_do_hash_original_falha(self):
        with self.assertRaisesRegex(ValueError,"SHA-256 original"):
            self._mutate(lambda d:d["canonical"].__setitem__(
                "original_pdf_sha256","0"*64))

    def test_datas_e_alerta_nao_podem_ser_corrigidos_sem_fonte(self):
        with self.assertRaisesRegex(ValueError,"Data de recurso"):
            self._mutate(lambda d:d["open_alerts"][0].__setitem__(
                "appeal_date_text","11 e 12/02/2027"))
        with self.assertRaisesRegex(ValueError,"Alerta encerrado"):
            def resolved(d):
                d["open_alerts"][0]["status"]="resolved"
                d["open_alerts"][0]["resolution_document_id"]="RET-001"
            self._mutate(resolved)

    def test_equivalencia_remota_sem_bytes_e_rejeitada(self):
        with self.assertRaisesRegex(ValueError,"prova independente"):
            self._mutate(lambda d:d["publication_observations"][0].__setitem__(
                "remote_pdf_equivalence","verified"))

    def test_hash_autodeclarado_nao_comprova_bytes_oficiais(self):
        def forjar(data):
            obs=data["publication_observations"][0]
            obs["remote_pdf_equivalence"]="verified"
            obs["download_bytes_sha256"]=data["canonical"]["original_pdf_sha256"]
            obs["status"]="observed_listing_remote_pdf_hash_verified"
        with self.assertRaisesRegex(ValueError,"prova independente"):
            self._mutate(forjar)

    def test_status_verificado_sem_bytes_nao_e_aceito(self):
        with self.assertRaisesRegex(ValueError,"prova independente"):
            self._mutate(lambda d:d["publication_observations"][0].__setitem__(
                "status","observed_listing_remote_pdf_hash_verified"))

    def test_publicacao_referencia_dominios_permitidos(self):
        self.assertTrue(_official_url(
            "https://portal.concurso.fundacaofapec.org.br/edital/ver/22"))
        self.assertTrue(_official_url("https://boletimoficial.ufms.br/"))
        self.assertFalse(_official_url("http://portal.concurso.fundacaofapec.org.br/"))
        self.assertFalse(_official_url("https://boletimoficial.ufms.br.evil.example/"))
        self.assertFalse(_official_url("https://example.org/retificacao.pdf"))

    def test_retirar_alerta_nao_elimina_pendencia(self):
        with self.assertRaisesRegex(ValueError,"Alerta cronológico"):
            self._mutate(lambda d:d.__setitem__("open_alerts",[]))

    def test_pdf_institucional_localizado_sem_equivalencia_de_bytes(self):
        refs=self.registry["institutional_pdf_observations"]
        self.assertEqual(len(refs),1)
        self.assertEqual(refs[0]["pdf_page_count_observed"],47)
        self.assertEqual(refs[0]["sei_process_visible"],"23104.030868/2026-19")
        self.assertEqual(refs[0]["remote_pdf_equivalence"],"unverified")
        self.assertIsNone(refs[0]["pdf_bytes_sha256"])

    def test_equivalencia_institucional_falsa_e_bloqueada(self):
        with self.assertRaisesRegex(ValueError,"Equivalência institucional indevida"):
            self._mutate(lambda d:d["institutional_pdf_observations"][0].__setitem__(
                "remote_pdf_equivalence","verified"))

    def test_data_alterada_no_documento_institucional_rejeitada(self):
        with self.assertRaisesRegex(ValueError,"Datas institucionais"):
            self._mutate(lambda d:d["institutional_pdf_observations"][0].__setitem__(
                "appeal_date_visible","11 e 12/02/2027"))

    def test_url_institucional_forjado_rejeitado(self):
        with self.assertRaisesRegex(ValueError,"URL institucional"):
            self._mutate(lambda d:d["institutional_pdf_observations"][0].__setitem__(
                "pdf_url","https://www.ufms.br.evil.example/fake.pdf"))

    def test_referencia_institucional_nao_pode_ser_removida(self):
        with self.assertRaisesRegex(ValueError,"Referência institucional"):
            self._mutate(lambda d:d.pop("institutional_pdf_observations"))

    def test_retirar_restricao_de_cobertura_falha(self):
        with self.assertRaisesRegex(ValueError,"exaustiva"):
            self._mutate(lambda d:d["last_check"].__setitem__("exhaustive",True))

class RetificacaoAdotadaTests(FontesOficiaisTests):
    """PEND-02: contraprovas da adoção da retificação nº 168 (cada exigência e cada divergência com a fonte separada)."""

    def falha(self,mensagem,change):
        with self.assertRaisesRegex(ValueError,mensagem):
            self._mutate(lambda d:change(d["verified_amendments"][0]))

    def test_a_adocao_valida_passa_e_nao_encerra_o_alerta(self):
        self.assertEqual(len(self.registry["verified_amendments"]),1)
        alerta=self.registry["open_alerts"][0]
        self.assertEqual((alerta["status"],alerta["resolution_document_id"]),("unresolved_source_inconsistency",None))
        self.assertEqual(self.registry["canonical"]["scope"],"não incorpora retificações")

    def test_evidencias_obrigatorias_uma_a_uma(self):
        for campo in ("document_id","official_issuer","official_publication_url","published_on","title","sha256_verified_bytes","repository_relative_path",
                      "target_original_or_previous_version","affected_items","human_review_before_normative_adoption"):
            with self.subTest(campo=campo):
                self.falha("evidência obrigatória",lambda a:a.pop(campo))

    def test_revisao_humana_e_o_estado_da_adocao(self):
        self.falha("evidência obrigatória|revisão humana obrigatória",lambda a:a.__setitem__("human_review_before_normative_adoption",False))
        for ruim in (None,{},{"decision":"pendente","reviewer":"proprietario","reviewed_on":"2026-11-30"},{"decision":"aprovado","reviewer":"sessao","reviewed_on":"2026-11-30"},"aprovado"):
            with self.subTest(ruim=ruim):
                self.falha("Revisão humana da retificação",lambda a:a.__setitem__("human_review",ruim))
        self.falha("fora de ordem",lambda a:a["human_review"].__setitem__("reviewed_on","2026-11-16"))  # revisão antes da publicação
        self.falha("fora de ordem",lambda a:a.__setitem__("adopted_on","2026-11-29"))  # adoção antes da revisão

    def test_nao_pode_alegar_equivalencia_nem_canonico_alterado(self):
        for valor in ("verified",True,None):
            with self.subTest(valor=valor):
                self.falha("equivalência remota",lambda a:a.__setitem__("remote_pdf_equivalence",valor))
        self.falha("canônico imutável",lambda a:a.__setitem__("canonical_unchanged",False))
        self.falha("canônico imutável",lambda a:a.pop("canonical_unchanged"))

    def test_bytes_caminho_e_url(self):
        self.falha("SHA-256 de retificação divergente",lambda a:a.__setitem__("sha256_verified_bytes","0"*64))
        self.falha("Caminho de retificação",lambda a:a.__setitem__("repository_relative_path","edital/retificacoes/RET-168/p01.txt"))
        self.falha("Caminho de retificação",lambda a:a.__setitem__("repository_relative_path","../RET-168.pdf"))
        self.falha("PDF de retificação ausente",lambda a:a.__setitem__("repository_relative_path","edital/retificacoes/NAO-EXISTE.pdf"))
        self.falha("fonte permitida",lambda a:a.__setitem__("official_publication_url","https://exemplo.com/edital/ver/22"))
        self.falha("fonte permitida",lambda a:a.__setitem__("official_publication_url","http://portal.concurso.fundacaofapec.org.br/edital/ver/22"))
        self.falha("fonte permitida",lambda a:a.__setitem__("official_publication_url","https://portal.concurso.fundacaofapec.org.br.atacante.com/x"))

    def test_divergencia_com_o_manifesto_da_fonte_separada(self):
        self.falha("manifesto",lambda a:a.__setitem__("document_id","RET-999"))
        self.falha("Efeitos revisados",lambda a:a.__setitem__("effects_reviewed",["E1","E2"]))
        self.falha("Efeitos revisados",lambda a:a.__setitem__("effects_reviewed",list(reversed(a["effects_reviewed"]))))
        self.falha("Efeitos revisados",lambda a:a.__setitem__("affected_items",a["affected_items"][:-1]))
        self.falha("diverge do manifesto",lambda a:a.__setitem__("published_on","2026-11-18"))
        self.falha("diverge do manifesto",lambda a:a.__setitem__("title","outro título"))
        self.falha("Alvo da retificação",lambda a:a.__setitem__("target_original_or_previous_version","Edital qualquer"))

    def test_o_canonico_nao_pode_ser_declarado_incorporado(self):
        with self.assertRaisesRegex(ValueError,"original|Original|canônico|incorpor"):
            self._mutate(lambda d:d["canonical"].__setitem__("scope","incorpora retificações"))

    def test_alerta_so_se_resolve_com_a_retificacao_que_o_resolve(self):
        def resolve(d):
            d["open_alerts"][0]["status"]="resolved"
            d["open_alerts"][0]["resolution_document_id"]="RET-168"
        with self.assertRaisesRegex(ValueError,"Alerta encerrado"):
            self._mutate(resolve)  # a nº 168 não muda as datas do alerta: resolvê-lo por ela é inconsistência

        def declara_sem_revisao(d):
            resolve(d)
            d["verified_amendments"][0]["resolves_alerts"]=["ALERTA-DOC-01"]  # declarar não basta: a revisão humana (escopo E1 a E8) não cita o alerta
        with self.assertRaisesRegex(ValueError,"Alerta encerrado"):
            self._mutate(declara_sem_revisao)

        def revisao_cita_sem_declarar(d):
            resolve(d)
            d["verified_amendments"][0]["human_review"]["scope"]="E1 a E8 e ALERTA-DOC-01"  # a revisão cita o alerta, mas a retificação não declara que o resolve
        with self.assertRaisesRegex(ValueError,"Alerta encerrado"):
            self._mutate(revisao_cita_sem_declarar)

    def test_duas_adocoes_com_o_mesmo_id_ou_lista_vazia_com_observacao_positiva(self):
        with self.assertRaises(ValueError):
            self._mutate(lambda d:d["verified_amendments"].append(copy.deepcopy(d["verified_amendments"][0])) or d["verified_amendments"][1].__setitem__("sha256_verified_bytes","1"*64))
        with self.assertRaisesRegex(ValueError,"sem evidência verificada"):
            def tira(d):
                d["verified_amendments"]=[]
                d["publication_observations"][0]["verified_amendment_found"]=True
            self._mutate(tira)

if __name__=="__main__":
    unittest.main()
