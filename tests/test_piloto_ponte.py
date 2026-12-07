"""Gate da ponte efetiva do piloto (Zapia no fluxo): arvore SINTETICA do `entrada`, contraprovas por elo. Sem rede, sem dado pessoal."""
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import canal_engenharia as ce  # noqa: E402
import canal_entrega as cen  # noqa: E402
import catalogo_zapia as cz  # noqa: E402
import piloto_ponte as pp  # noqa: E402

BASE = Path("comandos/engenharia")
MANIFESTO = {"gemini": {"prefixo": "n1w"}, "tec": {"pedido": "eng-9101"}, "ida": {"entrega": "ida-1.json"},
             "volta": {"eventos_promovidos": 2, "readback": True, "entregas": ["ent-0001"]}}


def grava(caminho: Path, obj, bruto=None):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_bytes(bruto if bruto is not None else json.dumps(obj, ensure_ascii=False, indent=1).encode("utf-8"))


def arvore(raiz: Path):
    # TEC: pedido do orquestrador e resposta da Zapia com eco do pedido e do catalogo
    pedido = ce.montar_pedido("eng-9101", "tec_listar_cadernos", {}, "teste sintetico")
    grava(raiz / BASE / "pedidos" / "eng-9101.json", pedido)
    rotulo = (ROOT / cz.PASTA / "tec_listar_cadernos.txt").read_text(encoding="utf-8").split("\n", 1)[0]
    grava(raiz / BASE / "respostas" / "eng-9101.json", {"id": "eng-9101", "pedido_sha16": ce.sha_pedido(pedido)[:ce.ECO], "estado": "RESPONDIDO",
          "itens": [{"rotulo": "catalogo", "valor": rotulo}, {"rotulo": "caderno 1", "valor": "caderno sintetico | 10 questões"}]})
    # GEMINI: registro N1X com a resposta da Zapia e o mesmo hash
    resp = b'{"itens": "resposta sintetica da Zapia"}'
    grava(raiz / "comandos" / "respostas" / "n1w-questao.json", None, resp)
    grava(raiz / BASE / "n1x" / "n1w" / "registro.json", {"veredito": "PRONTO_PARA_O_TUTOR", "parados": 0, "pendentes": 0, "ressalvas": ["autorrelato da Zapia"],
          "itens": {"n1w-questao.json": {"estado": "CONFERIDA", "comando_integro": True, "codigos_gates": [], "codigos_finos": [], "pedido_eng": "eng-9102",
                                         "resposta_sha256": hashlib.sha256(resp).hexdigest()}}})
    # IDA: recibo da promocao e recibo de volta da Zapia com o mesmo hash
    grava(raiz / "comandos" / "recibos" / "ida-1.json", {"hash_corpo": "a" * 64})
    grava(raiz / "comandos" / "entregas" / "ida-1.json", {"entrada_id": "ida-1.json", "hash_corpo": "a" * 64, "status": "ENTREGUE", "origem_declarada": "coach",
                                                          "entregue_em": "2026-12-10T12:00:00Z"})
    # VOLTA: entrega ENTR (pedido do dono, arquivo em entregas/, resposta da Zapia com eco)
    nome, conteudo = "piloto-resultado-20261210T100000.json", b'{"entrada_versao": 1}'
    ped = cen.montar_pedido("ent-0001", nome, conteudo)
    grava(raiz / BASE / "pedidos" / "ent-0001.json", ped)
    grava(raiz / cen.PASTA_ENTREGAS / nome, None, conteudo)
    grava(raiz / BASE / "respostas" / "ent-0001.json", {"id": "ent-0001", "pedido_sha16": ped["pedido_sha256"][:ce.ECO], "estado": "RESPONDIDO",
          "itens": [{"rotulo": "entrega", "valor": f"{nome} {ped['params']['blob_sha']}"}]})


class Base(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.raiz = Path(self.t.name)
        arvore(self.raiz)

    def tearDown(self):
        self.t.cleanup()

    def avalia(self, **mut):
        m = copy.deepcopy(MANIFESTO)
        m.update(mut)
        return pp.avaliar(self.raiz, m)


class CaminhoFeliz(Base):
    def test_zapia_nos_quatro_elos_da_ponte_efetiva_com_ressalvas_de_autorrelato(self):
        r = self.avalia()
        self.assertEqual(r["veredito"], "PONTE_EFETIVA_COM_RESSALVAS", r)
        self.assertEqual({e: v["estado"] for e, v in r["elos"].items()}, {"GEMINI": "PASS_COM_RESSALVA", "TEC": "PASS_COM_RESSALVA", "IDA": "PASS", "VOLTA": "PASS_COM_RESSALVA"})

    def test_cli_codigo_de_saida(self):
        m = self.raiz / "m.json"
        m.write_text(json.dumps(MANIFESTO))
        run = lambda: subprocess.run([sys.executable, str(ROOT / "scripts/piloto_ponte.py"), "--entrada", str(self.raiz), "--manifesto", str(m)], capture_output=True, text=True)
        self.assertEqual(run().returncode, 0)
        (self.raiz / "comandos" / "entregas" / "ida-1.json").unlink()
        r = run()
        self.assertEqual(r.returncode, 2)
        self.assertIn("PONTE_FALHA", r.stdout)


class ContraprovasPorElo(Base):
    def falha(self, elo, **mut):
        r = self.avalia(**mut)
        self.assertEqual(r["veredito"], "PONTE_FALHA", (elo, mut, r))
        self.assertEqual(r["elos"][elo]["estado"], "GAP", (elo, mut, r))

    def test_volta_sem_entrega_pelo_canal_entr_nao_tem_a_zapia_no_caminho(self):
        for v in ({"eventos_promovidos": 2, "readback": True, "entregas": []}, {"eventos_promovidos": 2, "readback": True, "entregas": ["dono_com_token_da_zapia"]},
                  {"eventos_promovidos": 2, "readback": True, "autoria": "zapia_chat"}):
            self.falha("VOLTA", volta=v)
        self.assertIn("ZAPIA_NAO_ENTREGOU", self.avalia(volta={"eventos_promovidos": 2, "readback": True, "entregas": []})["elos"]["VOLTA"]["motivo"])

    def test_volta_sem_readback_com_menos_de_dois_eventos_ou_formato_errado(self):
        e = ["ent-0001"]
        for v in ({"eventos_promovidos": 2, "readback": False, "entregas": e}, {"eventos_promovidos": 1, "readback": True, "entregas": e},
                  {"eventos_promovidos": "2", "readback": True, "entregas": e}, {"eventos_promovidos": True, "readback": True, "entregas": e},
                  {"eventos_promovidos": 2, "readback": True, "entregas": "ent-0001"}, {"eventos_promovidos": 2, "readback": True, "entregas": [e[0], e[0]]},
                  {"eventos_promovidos": 2, "readback": True}, None):
            self.falha("VOLTA", volta=v)

    def test_volta_entrega_nao_aceita_pelo_canal_entr(self):
        resp = self.raiz / BASE / "respostas" / "ent-0001.json"
        base = json.loads(resp.read_text())
        muts = (lambda d: d.update(estado="PARADO", codigo_parada="BLOB_DIFERENTE", itens=[{"rotulo": "motivo", "valor": "x"}]), lambda d: d.update(pedido_sha16="0" * ce.ECO),
                lambda d: d["itens"][0].update(valor="outro.json " + "0" * 40))
        for mut in muts:
            d = copy.deepcopy(base)
            mut(d)
            grava(resp, d)
            self.falha("VOLTA")
        grava(resp, base)
        (self.raiz / cen.PASTA_ENTREGAS / "piloto-resultado-20261210T100000.json").write_bytes(b"adulterado")  # arquivo alterado depois do pedido
        self.falha("VOLTA")
        (self.raiz / cen.PASTA_ENTREGAS / "piloto-resultado-20261210T100000.json").unlink()
        self.falha("VOLTA")
        self.falha("VOLTA", volta={"eventos_promovidos": 2, "readback": True, "entregas": ["ent-0002"]})

    def test_gemini_registro_incompleto_ou_resposta_adulterada(self):
        reg = self.raiz / BASE / "n1x" / "n1w" / "registro.json"
        base = json.loads(reg.read_text())
        for mut in (lambda d: d.update(veredito="PARADO"), lambda d: d.update(parados=1), lambda d: d.update(pendentes=1), lambda d: d["itens"].clear(),
                    lambda d: d["itens"]["n1w-questao.json"].update(estado="PARADA"), lambda d: d["itens"]["n1w-questao.json"].update(comando_integro=False),
                    lambda d: d["itens"]["n1w-questao.json"].update(codigos_gates=["X"]), lambda d: d["itens"]["n1w-questao.json"].update(resposta_sha256="0" * 64)):
            d = copy.deepcopy(base)
            mut(d)
            grava(reg, d)
            self.falha("GEMINI")
        grava(reg, base)
        (self.raiz / "comandos" / "respostas" / "n1w-questao.json").write_bytes(b"adulterada")
        self.falha("GEMINI")
        (self.raiz / "comandos" / "respostas" / "n1w-questao.json").unlink()
        self.falha("GEMINI")

    def test_gemini_prefixo_inseguro_ou_ausente(self):
        for p in ({"prefixo": "../x"}, {"prefixo": ""}, {"prefixo": "a/b"}, {}, None):
            self.falha("GEMINI", gemini=p)

    def test_tec_pedido_de_outra_origem_outra_operacao_ou_resposta_recusada(self):
        ped = self.raiz / BASE / "pedidos" / "eng-9101.json"
        base = json.loads(ped.read_text())
        for mut in (lambda d: d.update(origem="zapia"), lambda d: d.update(operacao="notebook_listar")):
            d = copy.deepcopy(base)
            mut(d)
            grava(ped, d)
            self.falha("TEC")
        grava(ped, base)
        resp = self.raiz / BASE / "respostas" / "eng-9101.json"
        r0 = json.loads(resp.read_text())
        for mut in (lambda d: d.update(pedido_sha16="0" * 16), lambda d: d.update(estado="PARADO", codigo_parada="BLOQUEIO", itens=[{"rotulo": "motivo", "valor": "x"}]),
                    lambda d: d["itens"].__setitem__(0, {"rotulo": "catalogo", "valor": "CATALOGO tec_listar_cadernos 0000000000000000"}),
                    lambda d: d["itens"].append({"rotulo": "x", "valor": "fulano@example.com"}),
                    lambda d: d["itens"].append({"rotulo": "x", "valor": "acertou 80% das questoes"})):  # desempenho do aluno e dado pessoal recusados pelo canal
            d = copy.deepcopy(r0)
            mut(d)
            grava(resp, d)
            self.falha("TEC")
        resp.unlink()
        self.falha("TEC")

    def test_tec_exige_operacao_tec_mesmo_com_resposta_valida_de_outra_operacao(self):
        url = "https://notebook.google.com/notebook/" + "a" * 8 + "-" + "b" * 4 + "-" + "c" * 4 + "-" + "d" * 4 + "-" + "e" * 12
        pedido = ce.montar_pedido("eng-9101", "notebook_relatar_tela", {"url": url}, "outra operacao")
        grava(self.raiz / BASE / "pedidos" / "eng-9101.json", pedido)
        grava(self.raiz / BASE / "respostas" / "eng-9101.json", {"id": "eng-9101", "pedido_sha16": ce.sha_pedido(pedido)[:ce.ECO], "estado": "RESPONDIDO",
              "itens": [{"rotulo": "tela", "valor": "texto da tela"}]})
        self.assertEqual(ce.conferir(self.raiz, "eng-9101")["veredito"], "ACEITA")  # o canal aceita; so o gate recusa por nao ser tec_*
        self.falha("TEC")

    def test_ida_sem_recibo_hash_diferente_ou_origem_invalida(self):
        ent = self.raiz / "comandos" / "entregas" / "ida-1.json"
        base = json.loads(ent.read_text())
        for mut in (lambda d: d.update(hash_corpo="b" * 64), lambda d: d.update(status="PENDENTE"), lambda d: d.update(origem_declarada="proprietario"),
                    lambda d: d.update(entrada_id="outro.json"), lambda d: d.update(extra=1)):
            d = copy.deepcopy(base)
            mut(d)
            grava(ent, d)
            self.falha("IDA")
        grava(ent, None, b"nao e json")
        self.falha("IDA")
        ent.unlink()
        self.falha("IDA")
        grava(ent, base)
        (self.raiz / "comandos" / "recibos" / "ida-1.json").unlink()
        self.falha("IDA")

    def test_manifesto_com_chave_estranha_ou_tipo_errado(self):
        for m in ({**MANIFESTO, "extra": 1}, [], None, "x"):
            r = pp.avaliar(self.raiz, m)
            self.assertEqual(r["veredito"], "PONTE_FALHA")

    def test_nenhum_elo_basta_sozinho(self):
        for elo, chave in (("GEMINI", "gemini"), ("TEC", "tec"), ("IDA", "ida"), ("VOLTA", "volta")):
            r = self.avalia(**{chave: None})
            self.assertEqual(r["veredito"], "PONTE_FALHA", elo)


class NoEntradaReal(unittest.TestCase):
    def test_o_estado_real_ainda_nao_tem_a_ponte_efetiva(self):
        # o repositorio publico nao contem o `entrada`; o teste prova so que um diretorio vazio nunca passa
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(pp.avaliar(Path(t), MANIFESTO)["veredito"], "PONTE_FALHA")


if __name__ == "__main__":
    unittest.main()
