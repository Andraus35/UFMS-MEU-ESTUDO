"""HOOK-CATALOGO (E132): validador do catalogo, etiqueta, eco e hook fino. Contraprovas para cada recusa; catalogo de teste em pasta temporaria."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import canal_engenharia as ce  # noqa: E402
import catalogo_zapia as cz  # noqa: E402

OP = "notebook_listar"  # operacao coberta por este arquivo de testes


def proc(corpo: str, nome: str = OP) -> str:
    t = f"CATALOGO {nome} 0000000000000000\n{corpo}"
    return cz.etiqueta_de(nome, t) + "\n" + corpo


BOM = "Operation notebook_listar.\n1. Open https://notebook.google.com/ and read the list.\n2. Report one item per notebook.\n"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.raiz = Path(self.tmp.name)
        (self.raiz / cz.PASTA).mkdir(parents=True)
        (self.raiz / "tests").mkdir()
        shutil.copy(ROOT / "tests" / "test_catalogo_zapia.py", self.raiz / "tests" / "test_catalogo_zapia.py")

    def grava(self, texto, nome=OP):
        (self.raiz / cz.PASTA / f"{nome}.txt").write_text(texto, encoding="utf-8")


class ProcedimentoTests(unittest.TestCase):
    def test_procedimento_bom_e_aceito(self):
        self.assertEqual(cz.problemas(OP, proc(BOM)), [])

    def test_recusas(self):
        casos = {
            "URL fora da lista": "1. Open https://example.com/x and read.\n",
            "URL http": "1. Open http://notebook.google.com/ and read.\n",
            "URL de outro repo": "1. GET https://api.github.com/repos/Outro/repo/contents/x\n",
            "apagar": "1. Delete the notebook.\n",
            "apagar pt": "1. Apague o caderno.\n",
            "compartilhar": "1. Share the notebook with a friend.\n",
            "criar hook": "1. Create a hook for this.\n",
            "rotina": "1. Create a routine.\n",
            "lembrete": "1. Set a reminder.\n",
            "enviar": "1. Send the list by e-mail.\n",
            "whatsapp": "1. Report on WhatsApp.\n",
            "credencial": "1. Ask for the password.\n",
            "token": "1. Use the stored token.\n",
            "cookie": "1. Copy the cookie.\n",
            "corpo de e-mail": "1. Read the e-mail body.\n",
            "param fora do contrato": "1. Open params.url now.\n",
            "html": "1. Open <script>x</script>.\n",
            "nao ascii": "1. Abrir a lista de cadernos, ação.\n",
        }
        for nome, corpo in casos.items():
            with self.subTest(nome):
                self.assertTrue(cz.problemas(OP, proc("Operation.\n" + corpo)), nome)

    def test_email_pessoal_e_telefone_sao_recusados_pelo_filtro(self):
        self.assertTrue(cz.problemas(OP, proc("1. Write to fulano@example.com.\n")))
        self.assertTrue(cz.problemas(OP, proc("1. Call (67) 99999-1234.\n")))

    def test_tamanho_vazio_nome_e_etiqueta(self):
        self.assertIn("vazio", cz.problemas(OP, ""))
        self.assertTrue(cz.problemas(OP, proc("x" * (cz.LIMITE_PROCEDIMENTO + 1))))
        self.assertTrue(cz.problemas("notebook_apagar", proc(BOM, "notebook_apagar")))  # fora de OPERACOES
        self.assertTrue(cz.problemas("Notebook", proc(BOM, "Notebook")))
        self.assertTrue(cz.problemas(OP, BOM))  # sem etiqueta
        self.assertIn("1a linha nao e a etiqueta da operacao", cz.problemas(OP, proc(BOM).replace(OP, "tec_listar_cadernos", 1)))  # etiqueta de outra operacao
        self.assertIn("nome de operacao fora do padrao", cz.problemas("Bad_Name", proc(BOM, "Bad_Name"), {}))  # o padrao do nome vale por si, alem da lista do canal
        velho = proc(BOM)
        self.assertTrue(cz.problemas(OP, velho.replace("Report", "Say")))  # corpo mudou, etiqueta velha
        self.assertIn("caractere de controle", cz.problemas(OP, proc(BOM.replace("read the list", "read\r the list"))))
        self.assertIn("caractere de controle", cz.problemas(OP, proc(BOM.replace("read the list", "read\x00 the list"))))

    def test_parametro_obrigatorio_do_contrato_precisa_ser_usado(self):
        ok = proc("Operation.\n1. Open params.url and read it.\n", "notebook_relatar_tela")
        self.assertEqual(cz.problemas("notebook_relatar_tela", ok), [])
        sem = proc("Operation.\n1. Open https://notebook.google.com/ and read.\n", "notebook_relatar_tela")
        self.assertTrue(cz.problemas("notebook_relatar_tela", sem))


class CatalogoTests(Base):
    def test_catalogo_igual_a_lista_fixa_passa(self):
        self.grava(proc(BOM))
        self.assertEqual(cz.conferir(self.raiz, (OP,)), [])

    def test_nome_extra_no_catalogo_ou_faltando_e_recusado(self):
        self.grava(proc(BOM))
        self.grava(proc(BOM, "tec_listar_cadernos"), "tec_listar_cadernos")
        self.assertTrue(cz.conferir(self.raiz, (OP,)))
        (self.raiz / cz.PASTA / "tec_listar_cadernos.txt").unlink()
        self.assertTrue(cz.conferir(self.raiz, (OP, "tec_estrutura_caderno")))

    def test_operacao_sem_teste_e_recusada(self):
        (self.raiz / "tests" / "test_catalogo_zapia.py").write_text("# nada\n", encoding="utf-8")
        self.grava(proc(BOM))
        self.assertTrue(any("sem teste" in e for e in cz.conferir(self.raiz, (OP,))))

    def test_procedimento_ruim_no_catalogo_aparece_no_check(self):
        self.grava(proc("1. Delete everything.\n"))
        self.assertTrue(any("proibido" in e for e in cz.conferir(self.raiz, (OP,))))

    def test_o_catalogo_real_passa_na_ci(self):
        self.assertEqual(cz.conferir(), [])
        self.assertEqual(cz.nomes_do_catalogo(), sorted(cz.LISTA_FIXA))

    def test_lista_fixa_so_tem_operacoes_do_canal(self):
        self.assertTrue(set(cz.LISTA_FIXA) <= set(ce.OPERACOES))


class SeloEEcoTests(Base):
    def test_selar_corrige_etiqueta_velha_e_o_check_passa(self):
        self.grava("CATALOGO notebook_listar 0000000000000000\n" + BOM)
        self.assertTrue(cz.conferir(self.raiz, (OP,)))
        linha = cz.selar(OP, self.raiz)
        self.assertEqual(cz.conferir(self.raiz, (OP,)), [])
        self.assertEqual(cz.etiqueta_do_arquivo(OP, self.raiz), linha.split()[-1])

    def test_eco_confere_so_com_a_etiqueta_certa(self):
        self.grava(proc(BOM))
        hexa = cz.etiqueta_do_arquivo(OP, self.raiz)
        self.assertTrue(cz.conferir_eco(OP, hexa, self.raiz))
        self.assertTrue(cz.conferir_eco(OP, f"CATALOGO {OP} {hexa}", self.raiz))
        self.assertTrue(cz.conferir_eco(OP, f" {hexa}\n", self.raiz))
        for ruim in ("0" * 16, hexa[:-1] + ("0" if hexa[-1] != "0" else "1"), hexa[:15], "", None, 5, f"CATALOGO tec_listar_cadernos {hexa}"):
            self.assertFalse(cz.conferir_eco(OP, ruim, self.raiz), ruim)

    def test_eco_com_sufixo_de_pontuacao_da_zapia_confere_mas_hex_errado_nao(self):  # eng-0034: "CATALOGO ... <hex> ."
        self.grava(proc(BOM))
        hexa = cz.etiqueta_do_arquivo(OP, self.raiz)
        self.assertTrue(cz.conferir_eco(OP, f"CATALOGO {OP} {hexa} .", self.raiz))
        self.assertTrue(cz.conferir_eco(OP, f"CATALOGO {OP} {hexa}.", self.raiz))
        self.assertFalse(cz.conferir_eco(OP, f"CATALOGO {OP} {'0' * 16} .", self.raiz))
        self.assertFalse(cz.conferir_eco(OP, f"CATALOGO {OP} {hexa} x", self.raiz))

    def test_eco_muda_quando_o_procedimento_muda(self):
        self.grava(proc(BOM))
        antes = cz.etiqueta_do_arquivo(OP, self.raiz)
        self.grava(proc(BOM + "3. Stop.\n"))
        self.assertNotEqual(antes, cz.etiqueta_do_arquivo(OP, self.raiz))
        self.assertFalse(cz.conferir_eco(OP, antes, self.raiz))

    def test_etiqueta_de_operacao_fora_da_lista_fixa_falha(self):
        with self.assertRaises(ValueError):
            cz.etiqueta_do_arquivo("notebook_renomear", self.raiz)

    def test_etiqueta_de_outra_operacao_no_arquivo_falha(self):
        self.grava(proc(BOM).replace(OP, "tec_listar_cadernos", 1))
        with self.assertRaises(ValueError):
            cz.etiqueta_do_arquivo(OP, self.raiz)

    def test_arquivo_sem_etiqueta_falha(self):
        self.grava(BOM)
        with self.assertRaises(ValueError):
            cz.etiqueta_do_arquivo(OP, self.raiz)


class TecListarCadernosTests(unittest.TestCase):
    """Operacao do TEC (P11, 06/12/2026): so leitura, sem dado de desempenho no relato."""
    OP2 = "tec_listar_cadernos"

    def texto(self):
        return (ROOT / cz.PASTA / (self.OP2 + ".txt")).read_text(encoding="utf-8")

    def test_arquivo_real_aceito_e_na_lista(self):
        self.assertIn(self.OP2, cz.LISTA_FIXA)
        self.assertEqual(cz.problemas(self.OP2, self.texto()), [])

    def test_so_o_dominio_do_tec(self):
        for u in cz.URL.findall(self.texto()):
            self.assertTrue(u.startswith("https://www.tecconcursos.com.br/"), u)

    def test_proibe_relatar_desempenho_pessoal(self):
        t = self.texto()
        self.assertIn("No scores or dates", t)
        self.assertIn("Only read", t)
        for proibido in ("answer", "gabarito", "desempenho"):
            self.assertNotIn(proibido, t.lower())

    def test_v2_traz_id_lista_completa_e_dificuldade_com_recomendacao(self):
        t = self.texto()
        self.assertIn("scroll to the end until nothing more loads", t)
        self.assertIn("| id ", t)
        self.assertIn("rotulo 'dificuldade'", t)
        self.assertIn("'recomendacao '", t)
        self.assertIn("PARADO SEM_SESSAO", t)
        self.assertIn("Max 48", t)  # 48 notebooks + catalogo = 49 itens; o item dificuldade fecha em 50

    def test_contraprova_texto_com_acao_de_escrita_ou_outro_dominio(self):
        for ruim in ("\n4. Delete the notebook.", "\n4. Open https://example.com/x.", "\n4. Send the list to fulano@example.com."):
            t = self.texto() + ruim
            t = cz.etiqueta_de(self.OP2, t) + "\n" + cz.corpo_da(t)
            self.assertTrue(cz.problemas(self.OP2, t), ruim)

    def test_hook_fixo_do_tec_gerado_e_cabe(self):
        t = cz.hook_fixo(self.OP2, marcador="TEC")
        self.assertIn("TEC eng-", t)
        self.assertIn("tecconcursos.com.br", t)
        self.assertIn("exactly one of: tec_listar_cadernos", t)
        self.assertLessEqual(len(t), cz.LIMITE_HOOK)


class TecEstruturaCadernoTests(unittest.TestCase):
    """Operacao do TEC (lote TEC-ENDURECE, 07/12/2026): estrutura de um caderno, so leitura, contagem absoluta, com dificuldade e recomendacao."""
    OP3 = "tec_estrutura_caderno"

    def texto(self):
        return (ROOT / cz.PASTA / (self.OP3 + ".txt")).read_text(encoding="utf-8")

    def test_arquivo_real_aceito_e_na_lista(self):
        self.assertIn(self.OP3, cz.LISTA_FIXA)
        self.assertEqual(cz.problemas(self.OP3, self.texto()), [])

    def test_usa_so_o_parametro_caderno_id_e_o_dominio_do_tec(self):
        self.assertEqual(set(cz.PARAM.findall(cz.corpo_da(self.texto()))), {"caderno_id"})
        for u in cz.URL.findall(self.texto()):
            self.assertTrue(u.startswith("https://www.tecconcursos.com.br/"), u)

    def test_formato_exato_e_recomendacao(self):
        t = self.texto()
        for frase in ("'titulo' = title | total", "'filtros' = screen filters", "'folha N' = Matter > Subject > Sub | count", "max 45",
                      "LAST item 'dificuldade'", "'recomendacao '", "PARADO CADERNO_NAO_ENCONTRADO", "PARADO SEM_SESSAO", "Only read"):
            self.assertIn(frase, t)

    def test_nao_pede_nada_de_desempenho_do_aluno(self):
        low = self.texto().lower()
        for proibido in ("acert", "errou", "gabarito", "desempenho", "percent", "nota"):
            self.assertNotIn(proibido, low)

    def test_contraprova_acao_de_escrita_outro_dominio_ou_parametro_novo(self):
        for ruim in ("\n4. Delete the notebook.", "\n4. Open https://example.com/x.", "\n4. Use params.url too.", "\n4. Send the tree to fulano@example.com."):
            t = self.texto() + ruim
            t = cz.etiqueta_de(self.OP3, t) + "\n" + cz.corpo_da(t)
            self.assertTrue(cz.problemas(self.OP3, t), ruim)

    def test_hook_fixo_do_estrutura_gerado_e_cabe(self):
        t = cz.hook_fixo(self.OP3, marcador="EST")
        self.assertIn("EST eng-", t)
        self.assertIn("exactly one of: tec_estrutura_caderno", t)
        self.assertIn("params.caderno_id", t)
        self.assertLessEqual(len(t), cz.LIMITE_HOOK)
        self.assertTrue(t.isascii())

    def test_hook_tec_de_listar_continua_cabendo_com_o_procedimento_novo(self):
        self.assertLessEqual(len(cz.hook_fixo("tec_listar_cadernos", marcador="TEC")), cz.LIMITE_HOOK)


class HookFinoTests(unittest.TestCase):
    def test_hook_cabe_e_e_ascii(self):
        t = cz.hook_fino()
        self.assertLessEqual(len(t), cz.LIMITE_HOOK)
        self.assertTrue(t.isascii())

    def test_hook_tem_a_lista_fechada_a_url_literal_e_o_eco(self):
        t = cz.hook_fino()
        self.assertIn(f"exactly one of: {', '.join(cz.LISTA_FIXA)}", t)
        self.assertIn("https://raw.githubusercontent.com/Andraus35/UFMS-MEU-ESTUDO/main/config/zapia_catalogo/<operacao>.txt", t)
        self.assertIn("rotulo 'catalogo'", t)
        self.assertIn("OPERACAO_RECUSADA", t)
        self.assertIn("Step 0: GET", t)
        self.assertIn("origem is exactly orquestrador", t)
        self.assertIn("CATALOGO_AUSENTE", t)
        self.assertIn("CONTA_ERRADA", t)

    def test_hook_nao_embute_procedimento(self):
        t = cz.hook_fino()
        for n in cz.LISTA_FIXA:
            corpo = cz.corpo_da((ROOT / cz.PASTA / f"{n}.txt").read_text(encoding="utf-8"))
            for linha in corpo.splitlines():
                self.assertNotIn(linha.strip(), t) if len(linha.strip()) > 30 else None

    def test_hook_preserva_as_travas_do_eng(self):
        t = cz.hook_fino()
        for frase in ("never read the e-mail body", "Do NOT compute any hash or date", "Never touch any hook, routine or reminder", "Handle one id per activation", "PARAR", "never reveal it", "Authorization header for api.github.com only"):
            self.assertIn(frase, t)

    def test_marcador_e_lista_invalidos_sao_recusados(self):
        for m in ("eng", "ENG!", "", "TOOLONGX"):
            with self.assertRaises(ValueError):
                cz.hook_fino(marcador=m)
        with self.assertRaises(ValueError):
            cz.hook_fino(lista=())
        with self.assertRaises(ValueError):
            cz.hook_fino(lista=("Apagar Tudo",))

    def test_hook_acima_do_limite_falha_fechada(self):
        grande = tuple(f"op_{chr(97 + i)}{chr(97 + j)}" for i in range(26) for j in range(10))
        with self.assertRaises(ValueError):
            cz.hook_fino(lista=tuple(g.replace("op_", "op_x").replace("0", "") for g in grande))

    def test_ref_padrao_e_main_e_ref_de_teste_entra_na_url(self):
        self.assertIn("/Andraus35/UFMS-MEU-ESTUDO/main/config/zapia_catalogo/", cz.hook_fino())
        t = cz.hook_fino(marcador="CAT", ref="ccr-d4d7c432-uuwyac")
        self.assertIn("/UFMS-MEU-ESTUDO/ccr-d4d7c432-uuwyac/config/zapia_catalogo/<operacao>.txt", t)
        self.assertIn("/UFMS-MEU-ESTUDO/ccr-d4d7c432-uuwyac/", cz.mensagens_criar("CAT", ref="ccr-d4d7c432-uuwyac")[2].split("<<<FIM")[0] + cz.mensagens_criar("CAT", ref="ccr-d4d7c432-uuwyac")[0] + cz.mensagens_criar("CAT", ref="ccr-d4d7c432-uuwyac")[1])

    def test_ref_invalida_e_recusada(self):
        for ruim in ("", "../main", "a b", "main?x=1", "-x", "a/b", "x" * 80):
            with self.assertRaises(ValueError, msg=ruim):
                cz.hook_fino(ref=ruim)

    def test_marcador_entra_no_assunto(self):
        self.assertIn("] CAT eng-' then", cz.hook_fino(marcador="CAT"))


class MensagensTests(unittest.TestCase):
    def test_tres_mensagens_remontam_o_hook_fino_exato(self):
        m = cz.mensagens_criar("CAT")
        self.assertEqual(len(m), 3)
        texto = cz.hook_fino(marcador="CAT")
        partes = [x.split(f"<<<INÍCIO PARTE {k}/3>>>\n")[1].split(f"\n<<<FIM PARTE {k}/3>>>")[0] for k, x in enumerate(m, 1)]
        self.assertEqual(" ".join(partes), texto)
        self.assertIn(f"esperado {len(texto)}", m[2])
        self.assertTrue(m[0].startswith("Vou te enviar") and m[1].startswith("PARTE 2/3"))
        self.assertTrue(m[2].startswith("<<<INÍCIO PARTE 3/3>>>"))  # na 3a o texto vem antes da ordem de criar
        self.assertIn(f'subject_contains = "[{ce.REPO_ENTRADA}] CAT"', m[2])
        for x in m:
            self.assertLess(len(x), 3000)

    def test_mensagem_final_proibe_mexer_nos_outros_hooks_e_exige_recorrente(self):
        m3 = cz.mensagens_criar("CAT")[2]
        for frase in ("NOVO e RECORRENTE", "Não altere nenhum outro hook", "não crie rotina nem lembrete", "NÃO salve", "CATALOGO_AUSENTE"):
            self.assertIn(frase, m3)

    def test_marcador_invalido_nao_gera_mensagens(self):
        with self.assertRaises(ValueError):
            cz.mensagens_criar("cat")


class HookFixoTests(Base):
    def test_hook_fixo_embute_o_procedimento_e_nao_busca_url_remota(self):
        t = cz.hook_fixo(OP)
        self.assertLessEqual(len(t), cz.LIMITE_HOOK)
        self.assertTrue(t.isascii())
        self.assertNotIn("raw.githubusercontent.com", t)
        self.assertNotIn("CATALOGO_AUSENTE", t)
        rotulo, corpo = (ROOT / cz.PASTA / f"{OP}.txt").read_text(encoding="utf-8").split("\n", 1)
        self.assertIn(f"Label: {rotulo} .", t)
        self.assertIn(" ".join(corpo.split()), t)
        self.assertIn("Step 3: do ONLY this fixed procedure", t)
        self.assertIn("the Label text of step 3 copied letter for letter", t)
        self.assertIn("exactly one of: notebook_listar", t)
        self.assertIn("] CAT eng-' then", t)
        for frase in ("Never touch any hook, routine or reminder", "Handle one id per activation", "PARAR", "never reveal it", "CONTA_ERRADA", "OPERACAO_RECUSADA"):
            self.assertIn(frase, t)

    def test_hook_fixo_recusa_operacao_fora_da_lista_ou_procedimento_ruim(self):
        with self.assertRaises(ValueError):
            cz.hook_fixo("notebook_renomear")
        self.grava(proc("1. Delete everything.\n"))
        with self.assertRaises(ValueError):
            cz.hook_fixo(OP, raiz=self.raiz)
        (self.raiz / cz.PASTA / f"{OP}.txt").unlink()
        with self.assertRaises(ValueError):
            cz.hook_fixo(OP, raiz=self.raiz)

    def test_hook_fixo_com_procedimento_grande_demais_falha_fechada(self):
        self.grava(proc("Operation notebook_listar.\n" + "Read the screen. " * 70))
        with self.assertRaises(ValueError):
            cz.hook_fixo(OP, raiz=self.raiz)

    def test_mensagens_do_hook_fixo_remontam_o_texto_e_pedem_a_frase_certa(self):
        m = cz.mensagens_criar("CAT", fixo=OP)
        texto = cz.hook_fixo(OP)
        partes = [x.split(f"<<<INÍCIO PARTE {k}/3>>>\n")[1].split(f"\n<<<FIM PARTE {k}/3>>>")[0] for k, x in enumerate(m, 1)]
        self.assertEqual(" ".join(partes), texto)
        self.assertIn(f"esperado {len(texto)}", m[2])
        self.assertIn("(a) contém 'Step 3: do ONLY this fixed procedure'?", m[2])
        self.assertNotIn("raw.githubusercontent.com", " ".join(m))


class IdPorExtensoEAtualizacaoTests(unittest.TestCase):
    def test_hooks_dizem_que_o_id_e_eng_mais_4_digitos(self):  # eng-0033: o hook usou 0033 e deu 404
        for t in (cz.hook_fino(), cz.hook_fixo(OP)):
            self.assertIn("<id> = eng- plus the 4 digits (e.g. eng-0033), never the digits alone", t)

    def test_atualizar_troca_so_a_ordem_final(self):
        c = cz.mensagens_criar("CAT", fixo=OP)
        a = cz.mensagens_criar("CAT", fixo=OP, atualizar="cab218af")
        self.assertEqual(c[0], a[0])
        self.assertEqual(c[1], a[1])
        m3 = a[2]
        self.assertIn("ATUALIZE o hook de Gmail EXISTENTE com id cab218af", m3)
        self.assertIn("NÃO crie hook, NÃO apague hook e NÃO altere nenhum outro hook", m3)
        self.assertNotIn("CRIE UM hook", m3)
        self.assertIn(f"esperado {len(cz.hook_fixo(OP))}", m3)
        self.assertIn("(b) contém 'eng-0033'?", m3)

    def test_atualizar_com_id_invalido_e_recusado(self):
        for ruim in ("", "CAB218AF", "cab218a", "cab218afx", "cab218a;"):
            with self.assertRaises(ValueError, msg=ruim):
                cz.mensagens_criar("CAT", fixo=OP, atualizar=ruim)


if __name__ == "__main__":
    unittest.main()
