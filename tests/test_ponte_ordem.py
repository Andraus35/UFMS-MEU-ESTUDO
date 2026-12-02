"""PTE-05: ordem com hash e texto do hook recorrente derivado por código. Dados SINTÉTICOS; nada é ativado nem enviado."""
import copy
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ponte_ordem as o  # noqa: E402
from zapia_n1_prep import FONTE_ARQUIVO  # noqa: E402

AGORA = datetime(2026, 12, 2, 12, 0, tzinfo=timezone.utc)
H = "a" * 64


def ordem(**kw):
    base = dict(eng_id="eng-9008", nome="n1m-fonte", hash_corpo=H, agora=AGORA)
    base.update(kw)
    return o.criar_ordem(**base)


class Criar(unittest.TestCase):
    def test_ordem_valida_e_deterministica(self):
        a, b = ordem(), ordem()
        self.assertEqual(a, b)
        self.assertEqual(o.validar_ordem(a, AGORA + timedelta(seconds=10)), (True, "OK"))
        self.assertEqual(a["arquivo"], "n1m-fonte.json")
        self.assertEqual(a["expira_em"], "2026-12-02T12:30:00Z")

    def test_recusa_valores_fora_do_padrao(self):
        for kw in ({"eng_id": "9008"}, {"nome": "n1m-outro"}, {"nome": "../x-fonte"}, {"hash_corpo": "A" * 64}, {"hash_corpo": "a" * 63},
                   {"validade_s": 59}, {"validade_s": 3601}, {"validade_s": True}, {"validade_s": "60"}):
            with self.subTest(kw=kw), self.assertRaises(o.OrdemInvalida):
                ordem(**kw)


class Validar(unittest.TestCase):
    def ok(self, d, **kw):
        return o.validar_ordem(d, kw.pop("agora", AGORA + timedelta(seconds=5)), **kw)

    def test_contraprovas(self):
        v = ordem()
        casos = {
            "PARADA_ATIVA": self.ok(v, parada_existe=True),
            "ORDEM_VENCIDA": self.ok(v, agora=AGORA + timedelta(seconds=1801)),
            "ORDEM_NO_FUTURO": self.ok(v, agora=AGORA - timedelta(seconds=1)),
            "ENG_ID_REPETIDO": self.ok(v, eng_ids_usados=["eng-9008"]),
            "JA_RESPONDIDO": self.ok(v, respondidos=["n1m-fonte"]),
            "FORMA_INVALIDA": self.ok([1, 2]),
        }
        for esperado, (ok, motivo) in casos.items():
            with self.subTest(esperado=esperado):
                self.assertFalse(ok)
                self.assertEqual(motivo, esperado)

    def test_adulteracao_de_qualquer_campo_e_detectada(self):
        v = ordem()
        mut = {"nome": "n1m-contraprova", "hash_corpo": "b" * 64, "eng_id": "eng-9999", "emitida_em": "2026-12-02T11:59:00Z"}
        for campo, valor in mut.items():
            d = copy.deepcopy(v)
            d[campo] = valor
            with self.subTest(campo=campo):
                ok, motivo = self.ok(d)
                self.assertFalse(ok)
                self.assertIn(motivo, {"HASH_DIVERGENTE", "FORMA_INVALIDA"})

    def test_estado_forma_e_janela_esticada(self):
        v = ordem()
        d = copy.deepcopy(v); d["estado"] = "ENCERRADA"
        self.assertEqual(self.ok(d)[1], "ESTADO_NAO_VIGENTE")
        d = copy.deepcopy(v); d["extra"] = 1
        self.assertEqual(self.ok(d)[1], "FORMA_INVALIDA")
        d = copy.deepcopy(v); del d["ordem_sha256"]
        self.assertEqual(self.ok(d)[1], "FORMA_INVALIDA")
        d = copy.deepcopy(v); d["expira_em"] = "2026-12-03T12:00:00Z"; d["ordem_sha256"] = o.hash_da_ordem(d)  # janela de 24 h, hash refeito
        self.assertEqual(self.ok(d)[1], "FORMA_INVALIDA")
        d = copy.deepcopy(v); d["arquivo"] = "outro.json"; d["ordem_sha256"] = o.hash_da_ordem(d)
        self.assertEqual(self.ok(d)[1], "FORMA_INVALIDA")
        d = copy.deepcopy(v); d["emitida_em"] = "ontem"
        self.assertEqual(self.ok(d)[1], "FORMA_INVALIDA")

    def test_janela_da_resposta(self):
        v = ordem()
        self.assertEqual(o.conferir_janela(v, "2026-12-02T12:10:00Z"), "OK")
        self.assertEqual(o.conferir_janela(v, "2026-12-02T12:30:01Z"), "FORA_DA_JANELA")
        self.assertEqual(o.conferir_janela(v, "2026-12-02T11:59:59Z"), "FORA_DA_JANELA")
        self.assertEqual(o.conferir_janela(v, None), "FORA_DA_JANELA")
        self.assertEqual(o.conferir_janela({}, "2026-12-02T12:10:00Z"), "FORA_DA_JANELA")


class Hook(unittest.TestCase):
    def texto(self, **kw):
        base = dict(fonte_arquivo=FONTE_ARQUIVO, fonte_nome="Fonte sintetica (teste)")
        base.update(kw)
        return o.renderizar_hook(**base)

    def test_cabe_no_limite_e_e_deterministico(self):
        t = self.texto()
        self.assertLessEqual(len(t), o.LIMITE_TAREFA_HOOK)
        self.assertEqual(t, self.texto())

    def test_guardas_herdadas_e_caminhos(self):
        t = self.texto()
        for trecho in (o.PARADA, o.ORDEM, "PARADA_ATIVA", "VIGENTE", "JA_RESPONDIDO", "CONTA_ERRADA", "Do NOT compute any hash", "never open, read or quote",
                       "at most ONE order per firing", "do NOT retry", "Never delete or edit", "never reveal it", o.REPO_ENTRADA, o.CREDENCIAL):
            self.assertIn(trecho, t)
        self.assertNotRegex(t, r"\{[A-Z_0-9]+\}")
        self.assertNotRegex(t, r"(?i)ghp_|github_pat_|bearer [a-z0-9]{10}")

    def test_conta_vem_da_fonte_unica(self):
        from canal_engenharia import CONTA_GOOGLE_NOTEBOOK
        self.assertIn(CONTA_GOOGLE_NOTEBOOK, self.texto())

    def test_aviso_so_pelo_app(self):
        """E117: a notificação dos hooks divergiu para WHATSAPP (autorrelato); o texto novo manda avisar só na conversa do app e nada por outro canal."""
        t = self.texto()
        for trecho in ("THIS app conversation", "never through WhatsApp, Telegram", "send nothing elsewhere"):
            self.assertIn(trecho, t)
        self.assertNotIn("Send exactly one notification", t)
        self.assertLessEqual(len(t), o.LIMITE_TAREFA_HOOK)

    def test_falha_fechada(self):
        for kw in ({"repo": "a b"}, {"credencial": "x y"}, {"fonte_arquivo": "../x"}, {"fonte_nome": "a\nb"}, {"fonte_nome": ""}):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                self.texto(**kw)

    def test_limite_de_4000_e_aplicado(self):
        antigo = o.LIMITE_TAREFA_HOOK
        o.LIMITE_TAREFA_HOOK = 100
        try:
            with self.assertRaises(ValueError):
                self.texto()
        finally:
            o.LIMITE_TAREFA_HOOK = antigo

    def test_cli_so_imprime(self):
        self.assertEqual(o.main([]), 2)
        self.assertEqual(o.main(["--hook"]), 2)
        self.assertEqual(o.main(["--hook", "--fonte-arquivo", FONTE_ARQUIVO, "--fonte-nome", "Fonte sintetica"]), 0)


if __name__ == "__main__":
    unittest.main()
