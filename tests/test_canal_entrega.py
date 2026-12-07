"""ENTR: canal em que a Zapia entrega a entrada a fila (VOLTA da ponte). Offline; entradas SINTETICAS."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import canal_engenharia as ce  # noqa: E402
import canal_entrega as c  # noqa: E402
import promotion_gate as pg  # noqa: E402

NOME = "piloto-resultado-20261210T100000.json"
CONTEUDO = b'{"entrada_versao": 1, "evento": {}, "origem": {}}'


def tree(raiz: Path, estado="RESPONDIDO", valor=None, conteudo=CONTEUDO):
    pedido = c.montar_pedido("ent-0001", NOME, CONTEUDO)
    (raiz / ce.BASE / "pedidos").mkdir(parents=True)
    (raiz / ce.BASE / "pedidos" / "ent-0001.json").write_text(json.dumps(pedido))
    (raiz / c.PASTA_ENTREGAS).mkdir(parents=True)
    (raiz / c.PASTA_ENTREGAS / NOME).write_bytes(conteudo)
    (raiz / ce.BASE / "respostas").mkdir(parents=True)
    resp = {"id": "ent-0001", "pedido_sha16": pedido["pedido_sha256"][:ce.ECO], "estado": estado,
            "itens": [{"rotulo": "entrega", "valor": valor or f"{NOME} {pedido['params']['blob_sha']}"}]}
    (raiz / ce.BASE / "respostas" / "ent-0001.json").write_text(json.dumps(resp))
    return pedido, resp


class Pedido(unittest.TestCase):
    def test_blob_sha_e_o_do_git_e_o_pedido_valida(self):
        p = c.montar_pedido("ent-0001", NOME, CONTEUDO)
        self.assertEqual(p["params"]["blob_sha"], pg.git_blob_sha(CONTEUDO))
        self.assertEqual(c.validar_pedido(p), (True, None))

    def test_contraprovas_do_pedido(self):
        for args in (("ent-1", NOME, CONTEUDO), ("ent-0001", "../x.json", CONTEUDO), ("ent-0001", "piloto-outro-20261210T100000.json", CONTEUDO),
                     ("ent-0001", NOME, b""), ("ent-0001", NOME, b"x" * 20000)):
            with self.assertRaises(ValueError):
                c.montar_pedido(*args)
        p = c.montar_pedido("ent-0001", NOME, CONTEUDO)
        for mut in (lambda d: d.update(origem="zapia"), lambda d: d.update(operacao="notebook_listar"), lambda d: d["params"].update(blob_sha="0" * 39),
                    lambda d: d["params"].update(extra=1), lambda d: d.update(pedido_sha256="0" * 64)):
            d = copy.deepcopy(p)
            mut(d)
            self.assertFalse(c.validar_pedido(d)[0])


class Conferencia(unittest.TestCase):
    def roda(self, **kw):
        with tempfile.TemporaryDirectory() as t:
            tree(Path(t), **kw)
            return c.conferir(t, "ent-0001")

    def test_aceita_a_entrega_fiel(self):
        r = self.roda()
        self.assertEqual((r["veredito"], r["nome"]), ("ACEITA", NOME))

    def test_recusa_valor_diferente_arquivo_alterado_e_resposta_parada(self):
        self.assertEqual(self.roda(valor=f"{NOME} " + "0" * 40)["codigo"], "ENTREGA_DIFERENTE_DO_PEDIDO")
        self.assertEqual(self.roda(valor="outro.json " + "a" * 40)["codigo"], "ENTREGA_DIFERENTE_DO_PEDIDO")
        self.assertEqual(self.roda(conteudo=CONTEUDO + b" ")["codigo"], "ARQUIVO_ALTERADO_DEPOIS_DO_PEDIDO")
        with tempfile.TemporaryDirectory() as t:
            p, r = tree(Path(t))
            r.update(estado="PARADO", codigo_parada="BLOB_DIFERENTE", itens=[{"rotulo": "motivo", "valor": "sha diferente"}])
            (Path(t) / ce.BASE / "respostas" / "ent-0001.json").write_text(json.dumps(r))
            self.assertEqual(c.conferir(t, "ent-0001")["codigo"], "PARADA_BLOB_DIFERENTE")
            r["itens"] = [{"rotulo": "motivo", "valor": "x"}, {"rotulo": "motivo", "valor": "y"}]
            (Path(t) / ce.BASE / "respostas" / "ent-0001.json").write_text(json.dumps(r))
            self.assertEqual(c.conferir(t, "ent-0001")["veredito"], "RECUSADA")

    def test_recusa_eco_errado_formato_e_ausencias(self):
        with tempfile.TemporaryDirectory() as t:
            p, r = tree(Path(t))
            for mut in (lambda d: d.update(pedido_sha16="0" * 16), lambda d: d.update(id="ent-0002"), lambda d: d.update(extra=1),
                        lambda d: d.update(itens=[]), lambda d: d.update(estado="OUTRO")):
                x = copy.deepcopy(r)
                mut(x)
                (Path(t) / ce.BASE / "respostas" / "ent-0001.json").write_text(json.dumps(x))
                self.assertEqual(c.conferir(t, "ent-0001")["veredito"], "RECUSADA")
            (Path(t) / ce.BASE / "respostas" / "ent-0001.json").unlink()
            self.assertEqual(c.conferir(t, "ent-0001")["codigo"], "ILEGIVEL")
            self.assertEqual(c.conferir(t, "../x")["codigo"], "ID")


class Hook(unittest.TestCase):
    def test_texto_fixo_cabe_e_traz_as_travas(self):
        t = c.hook_entrega()
        self.assertLessEqual(len(t), ce.LIMITE_TAREFA)
        self.assertTrue(t.isascii())
        for frase in ("ENTR ent-", "entregar_entrada", "BLOB_DIFERENTE", "FILA_OCUPADA", "PUT_DIVERGENTE", "copied letter for letter", "Do NOT compute any hash",
                      "Do not open any issue", "Handle one id per activation", "never reveal it", "PARAR"):
            self.assertIn(frase, t)
        for titulo in ("RESP <id>", "RESP ent", "issues"):
            self.assertNotIn(titulo, t)  # nao abre issue RESP, que reacenderia os outros hooks
        self.assertNotIn("notebook.google.com", t)

    def test_campainha_nao_colide_com_a_dos_outros_hooks(self):
        for outro in ("ENG", "N1X", "ASK", "ORDEM", "SINAL", "HOOK", "CAT", "TEC", "RESP"):
            self.assertNotIn(c.FILTRO, outro)
            self.assertNotIn(outro, c.FILTRO)

    def test_mensagens_de_criar_trazem_o_texto_exato_o_filtro_e_so_criam_hook_novo(self):
        import catalogo_zapia as cz
        t = c.hook_entrega()
        m = cz.mensagens_criar(c.FILTRO, conta="x@example.com", texto=t, chave="Step 5: PUT")
        self.assertEqual(len(m), 3)
        juntas = "".join(m)
        self.assertIn(f"[{ce.REPO_ENTRADA}] {c.FILTRO}", m[2])
        self.assertIn(f"(esperado {len(t)})", m[2])
        self.assertIn("Step 5: PUT", m[2])
        self.assertIn("Não altere nenhum outro hook", m[2])
        self.assertNotIn("ATUALIZE", juntas)
        # o texto montado das 3 partes e o do hook, sem perda
        import canal_pergunta as cp
        self.assertEqual(" ".join(cp.dividir_em_3(t)), t)

    def test_cli_montar_pedido_usa_o_nome_dado_e_recusa_nome_fora_do_formato(self):
        import io
        import contextlib
        with tempfile.TemporaryDirectory() as t:
            arq = Path(t) / "rec.json"
            arq.write_bytes(CONTEUDO)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(c.main(["--montar-pedido", "ent-0001", "--arquivo", str(arq), "--nome", NOME]), 0)
            self.assertEqual(json.loads(out.getvalue()), c.montar_pedido("ent-0001", NOME, CONTEUDO))
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(c.main(["--montar-pedido", "ent-0001", "--arquivo", str(arq)]), 1)  # rec.json fora do formato fechado
                self.assertEqual(c.main(["--montar-pedido", "ent-1", "--arquivo", str(arq), "--nome", NOME]), 1)


if __name__ == "__main__":
    unittest.main()
