"""HOOK-VIA (05/12/2026): pedido, resposta e ciclo completo do canal para atualizar hooks da Zapia. Contraprovas para cada recusa; ciclo com operações FALSAS."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import canal_engenharia as ce  # noqa: E402
import canal_hook as h  # noqa: E402
import hook_via  # noqa: E402
from ponte_chamador import Operacoes  # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cfg = Path(self.tmp.name) / "hooks.json"
        self.cfg.write_text(json.dumps({"hooks": {"eng": {"id": "9f622bbf"}, "n1x": {"id": "6894e510"}, "ordem": {"id": "abcdef12"}}}), encoding="utf-8")

    def resposta_perfeita(self, pedido, **mud):
        esp = h.itens_esperados(pedido["params"]["hook"])
        esp.update(mud)
        return {"id": pedido["id"], "pedido_sha16": pedido["pedido_sha256"][:16], "estado": "RESPONDIDO", "itens": [{"rotulo": k, "valor": v} for k, v in esp.items()]}


class PedidoTests(Base):
    def test_pedido_valido_para_os_tres_hooks(self):
        for n in h.NOMES:
            p = h.montar_pedido("eng-0027", n, "teste", self.cfg)
            self.assertTrue(h.validar_pedido(p, self.cfg))
            self.assertEqual(p["operacao"], "hook_atualizar")
            self.assertEqual(p["params"]["sha256"], h.sha_texto(h.texto_do_hook(n)))
            self.assertEqual(p["origem"], "orquestrador")

    def test_recusas_do_pedido(self):
        casos = [("eng-27", "eng"), ("eng-0027", "hook"), ("eng-0027", "HOOK"), ("eng-0027", "../eng")]
        for id_, nome in casos:
            with self.assertRaises(ValueError, msg=(id_, nome)):
                h.montar_pedido(id_, nome, "", self.cfg)
        with self.assertRaises(ValueError):
            h.montar_pedido("eng-0027", "eng", "x" * 301, self.cfg)
        with self.assertRaises(ValueError):
            h.montar_pedido("eng-0027", "eng", "ver <script>", self.cfg)

    def test_texto_acima_do_limite_ou_nao_ascii_no_eng_nao_gera_pedido(self):
        from unittest import mock
        with mock.patch.object(h, "texto_do_hook", return_value="a" * 4001):
            with self.assertRaises(ValueError):
                h.montar_pedido("eng-0027", "n1x", "", self.cfg)
        with mock.patch.object(h, "texto_do_hook", return_value="ação " * 10):
            with self.assertRaises(ValueError):
                h.montar_pedido("eng-0027", "eng", "", self.cfg)  # eng exige ASCII
            self.assertEqual(h.montar_pedido("eng-0027", "n1x", "", self.cfg)["params"]["caracteres"], "50")  # os outros aceitam acentos

    def test_frase_de_controle_ausente_do_texto_esperado_falha_fechada(self):
        from unittest import mock
        with mock.patch.dict(h.CONTROLES, {"eng": ("frase que nao existe no texto", "never delete", "Handle one id")}):
            with self.assertRaises(ValueError):
                h.itens_esperados("eng")

    def test_hook_sem_id_no_config_nao_gera_pedido(self):
        self.cfg.write_text(json.dumps({"hooks": {"eng": {"id": "9f622bbf"}, "n1x": {"id": "6894e510"}, "ordem": {"id": None}}}), encoding="utf-8")
        with self.assertRaises(ValueError):
            h.montar_pedido("eng-0027", "ordem", "", self.cfg)

    def test_config_com_id_malformado_ou_repetido_falha_fechada(self):
        for ids in ({"eng": "ZZZ", "n1x": "6894e510", "ordem": None}, {"eng": "9f622bbf", "n1x": "9f622bbf", "ordem": None}):
            self.cfg.write_text(json.dumps({"hooks": {k: {"id": v} for k, v in ids.items()}}), encoding="utf-8")
            with self.assertRaises(ValueError):
                h.ids_do_config(self.cfg)

    def test_pedido_adulterado_e_recusado(self):
        p = h.montar_pedido("eng-0027", "eng", "", self.cfg)
        for campo, valor in (("hook_id", "deadbeef"), ("caracteres", "1"), ("sha256", "0" * 64), ("texto", "comandos/engenharia/hooks/outro.txt"), ("controles", "x")):
            q = copy.deepcopy(p)
            q["params"][campo] = valor
            q["pedido_sha256"] = ce.sha_pedido(q)  # hash refeito: o conteúdo ainda precisa bater com o texto gerado por código
            self.assertFalse(h.validar_pedido(q, self.cfg), campo)
        q = copy.deepcopy(p)
        q["origem"] = "zapia"
        self.assertFalse(h.validar_pedido(q, self.cfg))
        q = copy.deepcopy(p)
        q["params"]["extra"] = "x"
        self.assertFalse(h.validar_pedido(q, self.cfg))

    def test_hook_hook_so_atualiza_a_lista_fechada_e_nunca_a_si_mesmo(self):
        t = h.hook_hook(config=self.cfg)
        self.assertLessEqual(len(t), ce.LIMITE_TAREFA)
        for i in ("9f622bbf", "6894e510", "abcdef12"):
            self.assertIn(i, t)
        for trecho in ("Never create a hook, never delete a hook", "NEVER change this hook", "do NOT remove or recreate it", "NAO_ATUALIZA", "OPERACAO_RECUSADA",
                       "Do NOT compute any hash", "Handle one id per activation", "'RESP '", "TEXTO_TAMANHO"):
            self.assertIn(trecho, t, trecho)
        self.assertEqual(h.extrair_id("[Andraus35/ufms-meu-estudo-entrada] HOOK eng-0027 (Issue #5)"), "eng-0027")
        for ruim in ("[Andraus35/ufms-meu-estudo-entrada] ENG eng-0027", "HOOK eng-0027", "[x/y] HOOK eng-0027", "[Andraus35/ufms-meu-estudo-entrada] HOOK eng-27"):
            self.assertIsNone(h.extrair_id(ruim))
        self.assertEqual(h.campainha("eng-0027"), "HOOK eng-0027")
        for outro in ("ENG", "N1X", "ASK", "ORDEM", "SINAL", "RESP"):
            self.assertNotIn(outro, h.FILTRO)


class CriacaoDoHookTests(Base):
    def test_tres_partes_remontam_o_texto_do_hook_e_protegem_os_outros_hooks(self):
        import re
        msgs = h.mensagens_criar_hook(config=self.cfg)
        self.assertEqual(len(msgs), 3)
        partes = [re.search(r"<<<INÍCIO PARTE %d/3>>>\n(.*?)\n<<<FIM PARTE %d/3>>>" % (k, k), m, re.S).group(1) for k, m in enumerate(msgs, 1)]
        self.assertEqual(" ".join(partes), h.hook_hook(config=self.cfg))
        m3 = msgs[2]
        for trecho in ('subject_contains = "[Andraus35/ufms-meu-estudo-entrada] HOOK"', "RECORRENTE", "não de uso único", "Não altere nenhum outro hook", "não execute a tarefa agora",
                       "NÃO crie", "lidos de volta", "NEVER change this hook"):
            self.assertIn(trecho, m3, trecho)

    def test_o_proprio_hook_nao_esta_na_lista_de_alvos(self):
        t = h.hook_hook(config=self.cfg)
        self.assertNotIn("hook", [n for n in h.NOMES])
        self.assertNotIn("HOOK", h.NOMES)
        self.assertTrue(t.count("NEVER change this hook") == 1)


class RespostaTests(Base):
    def setUp(self):
        super().setUp()
        self.p = h.montar_pedido("eng-0027", "n1x", "", self.cfg)

    def ver(self, r):
        return h.validar_resposta(r, self.p, self.cfg)

    def test_resposta_perfeita_e_aceita(self):
        self.assertEqual(self.ver(self.resposta_perfeita(self.p)), (True, None))

    def test_cada_divergencia_e_recusada_com_o_codigo_certo(self):
        esp = h.itens_esperados("n1x")
        for campo, codigo in (("caracteres", "TEXTO_DIVERGENTE"), ("inicio", "TEXTO_DIVERGENTE"), ("fim", "TEXTO_DIVERGENTE"), ("recorrente", "CONTROLE_FALHOU"),
                              ("habilitado", "CONTROLE_FALHOU"), ("c1", "CONTROLE_FALHOU"), ("c2", "CONTROLE_FALHOU"), ("c3", "CONTROLE_FALHOU")):
            r = self.resposta_perfeita(self.p, **{campo: "NAO" if campo[0] in "rhc" else "xxxx"})
            self.assertEqual(self.ver(r), (False, codigo), campo)
        self.assertEqual(set(esp), {"caracteres", "inicio", "fim", "recorrente", "habilitado", "c1", "c2", "c3"})

    def test_item_a_mais_a_menos_ou_repetido(self):
        r = self.resposta_perfeita(self.p)
        r["itens"].append({"rotulo": "extra", "valor": "x"})
        self.assertEqual(self.ver(r)[0], False)
        r = self.resposta_perfeita(self.p)
        r["itens"] = r["itens"][:-1]
        self.assertEqual(self.ver(r), (False, "ITENS_FORA_DO_ESPERADO"))
        r = self.resposta_perfeita(self.p)
        r["itens"].append(dict(r["itens"][0]))
        self.assertEqual(self.ver(r), (False, "ROTULO_REPETIDO"))

    def test_eco_do_hash_id_e_formato(self):
        r = self.resposta_perfeita(self.p)
        r["pedido_sha16"] = "0" * 16
        self.assertEqual(self.ver(r), (False, "HASH_NAO_CONFERE"))
        r = self.resposta_perfeita(self.p)
        r["id"] = "eng-0099"
        self.assertEqual(self.ver(r), (False, "ID_DIFERENTE"))
        self.assertEqual(self.ver({"x": 1}), (False, "FORMATO"))

    def test_resposta_com_segredo_ou_url_fora_da_lista_e_recusada(self):
        r = self.resposta_perfeita(self.p)
        r["itens"][1]["valor"] = "ghp_" + "a" * 30
        self.assertFalse(self.ver(r)[0])

    def test_parada_e_valida_mas_nao_e_atualizacao(self):
        r = {"id": self.p["id"], "pedido_sha16": self.p["pedido_sha256"][:16], "estado": "PARADO", "codigo_parada": "NAO_ATUALIZA", "itens": [{"rotulo": "motivo", "valor": "a ferramenta so cria de uso unico"}]}
        self.assertEqual(self.ver(r), (True, None))
        entrada = Path(self.tmp.name) / "entrada"
        for sub in ("pedidos", "respostas"):
            (entrada / ce.BASE / sub).mkdir(parents=True)
        (entrada / ce.BASE / "pedidos" / "eng-0027.json").write_text(json.dumps(self.p), encoding="utf-8")
        (entrada / ce.BASE / "respostas" / "eng-0027.json").write_text(json.dumps(r), encoding="utf-8")
        reg = h.conferir_hook(entrada, "eng-0027", self.cfg)
        self.assertEqual((reg["veredito"], reg["estado_da_resposta"], reg["codigo_parada"]), ("ACEITA", "PARADO", "NAO_ATUALIZA"))

    def test_conferir_do_canal_despacha_para_a_camada_2(self):
        entrada = Path(self.tmp.name) / "entrada2"
        for sub in ("pedidos", "respostas"):
            (entrada / ce.BASE / sub).mkdir(parents=True)
        (entrada / ce.BASE / "pedidos" / "eng-0027.json").write_text(json.dumps(self.p), encoding="utf-8")
        import unittest.mock as um
        with um.patch.object(h, "CONFIG", self.cfg), um.patch.object(h.validar_resposta, "__defaults__", (self.cfg, h.REPO_ENTRADA)):
            for modo, esperado in (("ok", "ACEITA"), ("caracteres", "RECUSADA")):
                r = self.resposta_perfeita(self.p) if modo == "ok" else self.resposta_perfeita(self.p, caracteres="1")
                (entrada / ce.BASE / "respostas" / "eng-0027.json").write_text(json.dumps(r), encoding="utf-8")
                reg = ce.conferir(entrada, "eng-0027")
                self.assertEqual(reg["veredito"], esperado, modo)
                if modo != "ok":
                    self.assertEqual(reg["codigo"], "TEXTO_DIVERGENTE")  # só a camada 2 pega isto: a camada 1 aceitaria

    def test_pedido_invalido_nao_valida_resposta(self):
        q = copy.deepcopy(self.p)
        q["params"]["hook_id"] = "deadbeef"
        q["pedido_sha256"] = ce.sha_pedido(q)
        self.assertEqual(h.validar_resposta(self.resposta_perfeita(self.p), q, self.cfg), (False, "PEDIDO_INVALIDO"))


class ContratosTests(unittest.TestCase):
    def test_zapia_md_e_e49_registram_a_via_com_os_limites(self):
        z = (ROOT / "agents" / "ZAPIA.md").read_text(encoding="utf-8").split("\n11. ", 1)[1].split("\n\n## ", 1)[0]
        for trecho in ("hook_atualizar", "lista fechada (ENG, N1X e ORDEM)", "**Nunca** cria hook", "**nunca** apaga", "**nunca** altera o hook HOOK", "NAO_ATUALIZA", "autorrelato (B)"):
            self.assertIn(trecho, z, trecho)
        e49 = (ROOT / "docs/governanca/E49_CANAL_ENGENHARIA_ZAPIA.md").read_text(encoding="utf-8").split("## Adendo de 05/12/2026: via HOOK (E131)", 1)[1]
        for trecho in ("fora** da lista", "config/hooks_zapia.json", "nunca** cria, apaga nem altera o próprio HOOK", "Risco aceito por ele", "autorrelato", "R3"):
            self.assertIn(trecho.replace("**", ""), e49.replace("**", ""), trecho)
        self.assertNotIn("hook_atualizar", ce.OPERACOES)  # a via tem módulo e hook próprios: a lista fechada do ENG não cresce

    def test_hooks_n1x_e_eng_continuam_proibindo_alterar_hook(self):
        import canal_n1x
        self.assertIn("Do not create, change or delete any hook", canal_n1x.hook_n1x(ce.REPO_ENTRADA))
        self.assertIn("never delete", ce.hook_engenharia(ce.REPO_ENTRADA))


class FalsasOps(Operacoes):
    """Zapia simulada: escreve a resposta (ou não) e a issue RESP; registra as chamadas."""

    def __init__(self, entrada, modo="ok", cfg=None):
        self.entrada, self.modo, self.cfg, self.chamadas = Path(entrada), modo, cfg, []

    def sincronizar(self, entrada):
        self.chamadas.append("sync")

    def publicar(self, entrada, caminhos, mensagem):
        self.chamadas.append(("publicar", tuple(caminhos)))

    def abrir_issue(self, titulo):
        self.chamadas.append(("issue", titulo))
        return "2026-12-05T00:00:00Z"

    def esperar_resposta(self, eng_id):
        self.chamadas.append(("esperar", eng_id))
        if self.modo == "sem_resposta":
            return None
        base = self.entrada / ce.BASE
        pedido = json.loads((base / "pedidos" / f"{eng_id}.json").read_text(encoding="utf-8"))
        esp = h.itens_esperados(pedido["params"]["hook"])
        if self.modo == "texto_divergente":
            esp["caracteres"] = "1"
        r = {"id": eng_id, "pedido_sha16": pedido["pedido_sha256"][:16], "estado": "RESPONDIDO", "itens": [{"rotulo": k, "valor": v} for k, v in esp.items()]}
        (base / "respostas").mkdir(parents=True, exist_ok=True)
        (base / "respostas" / f"{eng_id}.json").write_text(json.dumps(r), encoding="utf-8")
        if self.modo == "arquivo_trocado":
            (base / "hooks" / f"{pedido['params']['hook']}.txt").write_text("TEXTO TROCADO", encoding="utf-8")
        return "2026-12-05T00:01:00Z"


class CicloTests(Base):
    def setUp(self):
        super().setUp()
        self.entrada = Path(self.tmp.name) / "entrada"
        (self.entrada / ce.BASE / "pedidos").mkdir(parents=True)
        (self.entrada / ce.BASE / "pedidos" / "eng-0025.json").write_text("{}", encoding="utf-8")

    def roda(self, modo="ok", nome="eng"):
        ops = FalsasOps(self.entrada, modo)
        return hook_via.executar(self.entrada, nome, "teste", ops, self.cfg), ops

    def test_ciclo_completo_aceita_e_grava_registro_e_usa_o_proximo_id(self):
        reg, ops = self.roda()
        self.assertEqual((reg["veredito"], reg["id"], reg["hook"], reg["hook_id"]), ("ACEITA", "eng-0026", "eng", "9f622bbf"))
        self.assertTrue((self.entrada / ce.BASE / "registro" / "eng-0026.json").is_file())
        self.assertEqual((self.entrada / ce.BASE / "hooks" / "eng.txt").read_text(encoding="utf-8"), h.texto_do_hook("eng"))
        ordem = [c if isinstance(c, str) else c[0] for c in ops.chamadas]
        self.assertEqual(ordem, ["sync", "publicar", "issue", "esperar", "sync", "publicar"])
        self.assertIn(("issue", "HOOK eng-0026"), ops.chamadas)

    def test_parada_ativa_nao_envia_nada(self):
        (self.entrada / ce.BASE / "PARAR").write_text("", encoding="utf-8")
        reg, ops = self.roda()
        self.assertEqual(reg["veredito"], "PARADA_ATIVA")
        self.assertEqual(ops.chamadas, ["sync"])

    def test_sem_resposta_vira_codigo_e_nao_ha_registro_aceito(self):
        reg, _ = self.roda("sem_resposta")
        self.assertEqual((reg["veredito"], reg["codigo"]), ("SEM_RESPOSTA", "TEMPO_ESGOTADO"))

    def test_relato_que_nao_bate_e_recusado(self):
        reg, _ = self.roda("texto_divergente")
        self.assertEqual((reg["veredito"], reg["codigo"]), ("RECUSADA", "TEXTO_DIVERGENTE"))

    def test_arquivo_de_texto_trocado_depois_do_envio_e_recusado(self):
        reg, _ = self.roda("arquivo_trocado")
        self.assertEqual((reg["veredito"], reg["codigo"]), ("RECUSADA", "TEXTO_ALTERADO_NO_REPOSITORIO"))

    def test_hook_fora_da_lista_nao_envia_nada(self):
        ops = FalsasOps(self.entrada)
        with self.assertRaises(ValueError):
            hook_via.executar(self.entrada, "hook", "x", ops, self.cfg)
        self.assertNotIn("issue", [c if isinstance(c, str) else c[0] for c in ops.chamadas])

    def test_ids_nunca_se_repetem_e_respeitam_a_faixa(self):
        self.assertEqual(hook_via.proximo_id(self.entrada), "eng-0026")
        (self.entrada / ce.BASE / "pedidos" / "eng-9000.json").write_text("{}", encoding="utf-8")
        with self.assertRaises(Exception):
            hook_via.proximo_id(self.entrada)


class AtualizarOHookHookTests(Base):
    """06/12/2026: a Zapia atualiza, EM CONVERSA, a tarefa do hook HOOK (a via nunca o atualiza); o texto define <id> por extenso (o hook leu `0031` em vez de `eng-0031`)."""

    def test_texto_define_o_id_por_extenso_e_cabe(self):
        t = h.hook_hook(config=self.cfg)
        self.assertIn("<id> = eng- plus the 4 digits (e.g. eng-0031)", t)
        self.assertIn("failing URL and HTTP status", t)
        self.assertLessEqual(len(t), ce.LIMITE_TAREFA)

    def test_atualizar_so_muda_a_parte_3_e_nao_manda_criar(self):
        cri = h.mensagens_criar_hook(config=self.cfg)
        atu = h.mensagens_atualizar_hook("f741328c", config=self.cfg)
        self.assertEqual(len(atu), 3)
        self.assertEqual(atu[0], cri[0])
        self.assertEqual(atu[1], cri[1])
        self.assertIn("f741328c", atu[2])
        self.assertIn("ATUALIZE o hook de Gmail EXISTENTE", atu[2])
        self.assertNotIn("CRIE UM hook", atu[2])
        self.assertIn("NÃO crie hook, NÃO apague hook", atu[2])

    def test_id_do_hook_invalido_e_recusado(self):
        for ruim in ("", "F741328C", "f74132", "f741328c1", "../etc/x", None):
            with self.assertRaises(ValueError, msg=repr(ruim)):
                h.mensagens_atualizar_hook(ruim, config=self.cfg)


if __name__ == "__main__":
    unittest.main()
