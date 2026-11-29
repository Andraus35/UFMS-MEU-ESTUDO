"""Cenários adversariais do monitor FAPEC sem acesso à internet."""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from monitor_fapec import assess_portal_html, check_live, FAPEC_URL

CONTEST="CONCURSO PÚBLICO PARA INGRESSO NA CARREIRA DE TÉCNICO-ADMINISTRATIVOS EM EDUCAÇÃO DA FUNDAÇÃO UNIVERSIDADE FEDERAL DE MATO GROSSO DO SUL"
OPENING="EDITAL PROGEP/UFMS N. º 001/2026 - Edital de Abertura"

class PortalMonitorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.real=json.loads((ROOT/"edital/fontes_oficiais.json").read_text(encoding="utf-8"))
        # Cenários antigos: linha de base da observação de 04/11/2026 (só o edital de abertura).
        cls.registry=dict(cls.real,publication_observations=cls.real["publication_observations"][:1])

    def assess(self,extra="",opening=OPENING,contest=CONTEST):
        html="<html><body>"+contest+"<p>30/10/2026</p><p>"+opening+"</p><a>DOWNLOAD</a>"+extra+"</body></html>"
        return assess_portal_html(html,self.registry)

    def test_abertura_conhecida_e_apenas_estavel_na_pagina(self):
        value=self.assess()
        self.assertEqual(value["status"],"no_change_observed_on_single_page")
        self.assertFalse(value["publication_candidate"])
        self.assertIn("outras fontes não foram cobertas",value["reason"])

    def page_atual(self,extra=""):
        items="".join(f"<p>{i['date'][8:]}/{i['date'][5:7]}/{i['date'][:4]}</p><p>{i['label']}</p><a>DOWNLOAD</a>"
                      for i in self.real["publication_observations"][-1]["listing_items_observed"])
        return "<html><body>"+CONTEST+items+extra+"</body></html>"

    def test_linha_de_base_atual_com_retificacao_ja_registrada_nao_dispara(self):
        v=assess_portal_html(self.page_atual(),self.real)
        self.assertEqual(v["status"],"no_change_observed_on_single_page")

    def test_item_novo_depois_da_linha_de_base_atual_dispara(self):
        v=assess_portal_html(self.page_atual("<p>01/12/2026</p><p>EDITAL PROGEP/UFMS Nº 180 - RETIFICAÇÃO DO EDITAL Nº 168</p><a>DOWNLOAD</a>"),self.real)
        self.assertEqual(v["status"],"needs_manual_review")

    def test_nova_marca_sem_download_extra_dispara_na_linha_atual(self):
        v=assess_portal_html(self.page_atual("<span>Errata</span>"),self.real)
        self.assertEqual(v["status"],"needs_manual_review")
        self.assertIn("errata",v["marker_words"])

    def test_rotulo_conhecido_removido_dispara_na_linha_atual(self):
        html=self.page_atual().replace("RETIFICAÇÃO DO EDITAL PROGEP/UFMS Nº 152","TEXTO ALTERADO")
        self.assertEqual(assess_portal_html(html,self.real)["status"],"needs_manual_review")

    def test_registro_real_tem_observacao_nova_sem_verificar_pdf(self):
        o=self.real["publication_observations"][-1]
        self.assertEqual((o["observed_date"],o["listing_count_observed"]),("2026-11-29",3))
        self.assertEqual((o["remote_pdf_equivalence"],o["download_bytes_sha256"],o["verified_amendment_found"]),("unverified",None,False))
        self.assertTrue(o["listing_mentions_retification"])

    def test_publicacao_adicional_exige_revisao(self):
        v=self.assess("<p>02/11/2026</p><p>EDITAL DE RETIFICAÇÃO 002/2026</p><a>DOWNLOAD</a>")
        self.assertEqual(v["status"],"needs_manual_review")
        self.assertTrue(v["publication_candidate"])

    def test_doiso_downloads_sem_palavra_chave_sinaliza(self):
        v=self.assess("<a>DOWNLOAD</a>")
        self.assertEqual(v["status"],"needs_manual_review")
        self.assertEqual(v["download_links_text_count"],2)

    def test_nao_confunde_outro_concurso(self):
        v=self.assess(contest="CONCURSO MUNICIPAL DE OUTRA CIDADE")
        self.assertEqual(v["status"],"unverifiable")
        self.assertFalse(v["publication_candidate"])

    def test_nao_presume_concordancia_com_label_alterado(self):
        v=self.assess(opening="EDITAL PROGEP/UFMS Nº 152/2026 - Outro texto")
        self.assertEqual(v["status"],"needs_manual_review")

    def test_script_injetado_nao_fabricara_retificacao(self):
        v=self.assess("<script>RETIFICAÇÃO URGENTE; DOWNLOAD</script>")
        self.assertEqual(v["status"],"no_change_observed_on_single_page")

    def test_sinaliza_errata_sem_pdf(self):
        v=self.assess("<span>Errata publicada</span>")
        self.assertEqual(v["status"],"needs_manual_review")
        self.assertIn("errata",v["marker_words"])

    def test_html_vazio_falha_inconclusivamente(self):
        v=assess_portal_html("<html><body></body></html>",self.registry)
        self.assertEqual(v["status"],"unverifiable")

    def test_erro_de_rede_nao_confirma_estabilidade(self):
        with patch("monitor_fapec.urlopen",side_effect=URLError("offline")):
            v=check_live(self.registry)
        self.assertEqual(v["status"],"unverifiable")
        self.assertFalse(v["publication_candidate"])

if __name__=="__main__":
    unittest.main()
