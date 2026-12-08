import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import n1x_fila as f  # noqa: E402

AGORA = datetime(2026, 12, 7, 22, 0, 0, tzinfo=timezone.utc)
MODELO = next(x for x in json.loads((ROOT / f.MODELO["arquivo"]).read_text(encoding="utf-8"))["itens"] if x["nome"] == f.MODELO["nome"])["prompt"]
NORMA = ("RESOLUÇÃO Nº 1 Art. 1º Fica aprovada a norma, na forma do Anexo a esta Resolução e demais disposições aplicáveis ao caso concreto. ANEXO ESTATUTO TÍTULO I "
         "Art. 1º A Universidade é uma fundação pública de ensino superior, com sede e foro na capital do Estado, vinculada ao Ministério da Educação. "
         "§ 1º A Universidade adota, como designação simplificada, a sigla indicada neste Estatuto para todos os fins legais. "
         "§ 2º (Revogado) este parágrafo foi revogado pela resolução posterior que alterou o texto da norma para o caso. "
         "Art. 2º São instrumentos institucionais: I – a Constituição; II – a lei; III – o Estatuto; e IV – os regimentos internos da instituição. "
         "Art. 3º A Universidade adotará regime administrativo descentralizado, coordenado pela Administração Central, localizada na capital do Estado. CAPÍTULO II DA AUTONOMIA")


class CandidatosTest(unittest.TestCase):
    def setUp(self):
        self.c = f.candidatos(NORMA)

    def test_so_o_anexo_e_so_o_que_cabe_no_formato(self):
        r = [c["rotulo"] for c in self.c]
        self.assertEqual(r, ["Art. 1º", "Art. 1º, § 1º", "Art. 3º"])  # fora: a resolução de aprovação, o revogado e o artigo com `;` e `:`

    def test_nenhum_candidato_estoura_o_conferidor(self):
        import notebook_response_check as nrc
        for c in self.c:
            self.assertLessEqual(c["caracteres"], f.MAX_CHARS)
            self.assertLessEqual(len(nrc._FRASE.findall(c["texto"] + " ")), 2)
            self.assertNotIn(";", c["texto"])
            self.assertNotIn(":", c["texto"])

    def test_nao_corta_no_titulo_seguinte_e_nao_repete_texto(self):
        self.assertNotIn("CAPÍTULO", self.c[-1]["texto"])
        dup = f.candidatos(NORMA + " Art. 3º A Universidade adotará regime administrativo descentralizado, coordenado pela Administração Central, localizada na capital do Estado.")
        self.assertEqual(len(dup), len(self.c))

    def test_artigo_10_em_diante_sem_ordinal_recebe_o_rotulo_certo(self):
        t = ("ANEXO Art. 9º A Universidade possui estrutura administrativa própria e autonomia para organizar seus serviços internos. "
             "Art. 10. A Universidade manterá sistema de bibliotecas integrado para apoio ao ensino, à pesquisa e à extensão. "
             "§ 1º A coordenação do sistema ficará a cargo de unidade própria da Administração Central da Universidade.")
        # "Art. 10. A ..." tem 3 fins de frase pela contagem do conferidor (Art., 10. e o ponto final): o caput sem ordinal NUNCA passa na citação, então fica fora; o parágrafo leva o rótulo certo
        self.assertEqual([c["rotulo"] for c in f.candidatos(t)], ["Art. 9º", "Art. 10, § 1º"])

    def test_texto_curto_demais_ou_longo_demais_fica_fora(self):
        self.assertEqual(f.candidatos("Art. 1º Curto demais. Art. 2º " + "x " * 300 + "."), [])


class RankingTest(unittest.TestCase):
    def test_numero_e_mandato_pesam_mais_que_texto_neutro_e_a_ordem_e_deterministica(self):
        a = {"rotulo": "Art. 1º", "texto": "A Universidade adota a sigla indicada neste Estatuto para todos os fins legais."}
        b = {"rotulo": "Art. 2º", "texto": "O mandato do Reitor será de quatro anos, permitida uma única recondução para o mesmo cargo."}
        r = f.pontuar([a, b])
        self.assertEqual([x["rotulo"] for x in r], ["Art. 2º", "Art. 1º"])
        self.assertGreater(r[0]["score"], r[1]["score"])
        self.assertIn("numero_prazo_mandato", r[0]["criterios"])
        self.assertEqual(f.pontuar([b, a]), r)
        self.assertEqual(r[1]["criterios"], [])

    def test_nao_altera_a_entrada(self):
        a = {"rotulo": "Art. 1º", "texto": "É vedado ao servidor receber presente."}
        f.pontuar([a])
        self.assertNotIn("score", a)


class PromptTest(unittest.TestCase):
    def test_item_deriva_do_modelo_do_tutor_e_passa_na_conferencia(self):
        it = f.item_do_dispositivo("n1an-fonte.json", "Estatuto da UFMS", "Art. 1º", MODELO)
        import n1x_normas_prep as p
        with tempfile.TemporaryDirectory() as d:
            arq = Path(d) / "p.json"
            arq.write_text(json.dumps({"itens": [it]}, ensure_ascii=False), encoding="utf-8")
            self.assertEqual(p.carregar(arq)[0]["nome"], "n1an-fonte.json")
            it["prompt"]["metodo"] = "Faça dez perguntas."
            arq.write_text(json.dumps({"itens": [it]}, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(ValueError):
                p.carregar(arq)

    def test_topico_longo_demais_e_recusado(self):
        with self.assertRaises(ValueError):
            f.prompt_do_dispositivo("N" * 200, "Art. 1º", MODELO)


class AlocacaoTest(unittest.TestCase):
    def test_prefixo_e_id_nunca_repetem(self):
        self.assertEqual(f.proximo_prefixo({"n1aa", "n1ab"}), "n1ac")
        self.assertEqual(f.proximo_prefixo({f"n1a{x}" for x in "abcdefghijklmnopqrstuvwxyz"}), "n1ba")
        self.assertEqual(f.proximo_id([]), 9100)
        self.assertEqual(f.proximo_id(["eng-9072", "eng-9103", "eng-0001", "lixo", None]), 9104)
        with self.assertRaises(ValueError):
            f.proximo_prefixo({f"n1{a}{b}" for a in "abcdefghijklmnopqrstuvwxyz" for b in "abcdefghijklmnopqrstuvwxyz"})


class Falso(f.Executor):
    def __init__(self, respostas):
        self.respostas, self.prefixos, self.ids, self.publicados, self.campainhas = list(respostas), set(), [], [], []

    def usados(self):
        return set(self.prefixos), list(self.ids)

    def publicar(self, prefixo, kit):
        self.prefixos.add(prefixo)
        self.publicados.append((prefixo, kit["nome"], kit["meta"]["fonte_nome"]))

    def abrir_campainha(self, prefixo, eng_id):
        self.ids.append(eng_id)
        self.campainhas.append((prefixo, eng_id))

    def esperar_e_conferir(self, prefixo):
        return self.respostas.pop(0)


OK = {"veredito": "PRONTO_PARA_O_TUTOR", "estado": "CONFERIDA", "conferencia": None}
FALHA = {"veredito": "N1_NAO_PROVADO", "estado": "RECUSADA", "conferencia": "SEM_CITACAO_ABERTA"}
DISP = [{"norma": "Estatuto da UFMS", "rotulo": "Art. 1º", "texto": "Art. 1º A Universidade é uma fundação pública de ensino superior, com sede e foro na capital do Estado."}]


class RodarTest(unittest.TestCase):
    def test_sucesso_de_primeira(self):
        e = Falso([OK])
        r = f.rodar(DISP, e, MODELO, AGORA)
        self.assertEqual(r["resumo"], {"dispositivos": 1, "dispositivos_com_sucesso": 1, "rodadas": 1, "rodadas_com_sucesso": 1})
        self.assertEqual(e.publicados, [("n1aa", "n1aa-fonte.json", "n1aa.txt")])
        self.assertEqual(e.campainhas, [("n1aa", "eng-9100")])

    def test_falha_repete_com_prefixo_e_id_novos_e_a_taxa_conta_as_duas(self):
        e = Falso([FALHA, OK])
        r = f.rodar(DISP, e, MODELO, AGORA)
        self.assertEqual(r["resumo"], {"dispositivos": 1, "dispositivos_com_sucesso": 1, "rodadas": 2, "rodadas_com_sucesso": 1})
        self.assertEqual([c[0] for c in e.campainhas], ["n1aa", "n1ab"])
        self.assertEqual([c[1] for c in e.campainhas], ["eng-9100", "eng-9101"])

    def test_para_no_limite_de_tentativas(self):
        e = Falso([FALHA, FALHA, FALHA])
        r = f.rodar(DISP, e, MODELO, AGORA, tentativas=2)
        self.assertEqual(r["resumo"]["rodadas"], 2)
        self.assertFalse(r["dispositivos"][0]["sucesso"])

    def test_sem_resposta_nao_repete_as_cegas(self):
        e = Falso([{"sem_resposta": True}, OK])
        r = f.rodar(DISP, e, MODELO, AGORA, tentativas=3)
        self.assertEqual(r["resumo"]["rodadas"], 1)
        self.assertTrue(r["dispositivos"][0]["tentativas"][0]["sem_resposta"])

    def test_tentativas_fora_do_intervalo_recusadas(self):
        for t in (0, 4, True, "2", None):
            with self.assertRaises(ValueError, msg=repr(t)):
                f.rodar(DISP, Falso([OK]), MODELO, AGORA, tentativas=t)

    def test_veredito_de_sucesso_exige_os_dois_campos(self):
        e = Falso([{"veredito": "PRONTO_PARA_O_TUTOR", "estado": "RECUSADA"}, {"veredito": "N1_NAO_PROVADO", "estado": "CONFERIDA"}])
        self.assertFalse(f.rodar(DISP, e, MODELO, AGORA)["dispositivos"][0]["sucesso"])

    def test_fonte_vazia_ou_com_byte_nulo_para_antes_de_publicar(self):
        e = Falso([OK])
        with self.assertRaises(ValueError):
            f.rodar([{**DISP[0], "texto": "   "}], e, MODELO, AGORA)
        self.assertEqual(e.publicados, [])


class CliTest(unittest.TestCase):
    def test_rodar_sem_efetivar_so_imprime_e_recusa_dispositivo_fora_do_formato(self):
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "n.txt").write_text(NORMA, encoding="utf-8")
            (d / "l.json").write_text(json.dumps([{"norma": "Estatuto", "rotulo": "Art. 1º"}]), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(f.main(["--rodar", str(d / "l.json"), "--texto", str(d / "n.txt"), "--entrada", str(d)]), 0)
            self.assertIn("faria", out.getvalue())
            (d / "l.json").write_text(json.dumps([{"norma": "Estatuto", "rotulo": "Art. 2º"}]), encoding="utf-8")
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(f.main(["--rodar", str(d / "l.json"), "--texto", str(d / "n.txt"), "--entrada", str(d)]), 2)
            self.assertIn("fora dos candidatos", err.getvalue())


if __name__ == "__main__":
    unittest.main()
