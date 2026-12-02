"""PTE-06 (PP-05): chamador da amostra da ponte, testado com `Operacoes` FALSA (nenhum git, gh ou rede) e com executor falso para `OperacoesReais`.
Os limites usados nas guardas são os APROVADOS do repositório (config/ponte_amostra_limites.json); os dados do `entrada` abaixo são SINTÉTICOS."""
import hashlib
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ponte_chamador as c  # noqa: E402
import ponte_amostra_guardas as g  # noqa: E402

AGORA = datetime(2026, 12, 2, 12, 0, tzinfo=timezone.utc)
TEXTO = {"fonte": "PROMPT FONTE v2", "contraprova": "PROMPT CONTRAPROVA v2", "questao": "PROMPT QUESTAO v2"}


def escreve(caminho: Path, dado):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dado), encoding="utf-8")


def comando(texto):
    return {"schema_version": "1.0", "origin": "tutor", "operation": "enviar_prompt_notebook", "params": {"prompt": texto}}


def rodada(entrada: Path, prefixo, textos=TEXTO, estados=None, hora="2026-12-01T10:00:00Z", com_tempos=True):
    """Grava uma rodada sintética: comandos validados, registro e (opcional) execucoes.json."""
    estados = estados or {p: {"estado": "CONFERIDA"} for p in g.PROMPTS}
    itens, tempos = {}, {}
    for k, p in enumerate(g.PROMPTS):
        nome = f"{prefixo}-{p}"
        escreve(entrada / "comandos" / "validados" / f"{nome}.json", comando(textos[p]))
        itens[f"{nome}.json"] = {"codigos_gates": [], "codigos_finos": [], "pedido_eng": f"eng-{9000 + k}", **estados[p]}
        tempos[nome] = {"em": f"2026-12-01T10:0{k}:00Z", "resposta_em": f"2026-12-01T10:0{k}:59Z", "origem": "issues_do_github"}
    escreve(entrada / c.N1X / prefixo / "registro.json", {"itens": itens})
    if com_tempos:
        escreve(entrada / c.N1X / prefixo / "execucoes.json", tempos)


def isolado(cls):
    """Os testes antigos não dependem das aprovações REAIS do repositório (config/ponte_prompts_aprovados.json): sem aprovação, como antes do PTE-12."""
    original = cls.setUp

    def setUp(self):
        p = mock.patch.object(c, "prompts_aprovados", return_value={})
        p.start()
        self.addCleanup(p.stop)
        original(self)
    cls.setUp = setUp
    return cls


class OpsFalsa(c.Operacoes):
    def __init__(self, resposta="2026-12-02T12:03:00Z", textos=TEXTO, meta_ok=True):
        self.chamadas, self.resposta, self.textos, self.meta_ok = [], resposta, textos, meta_ok

    def preparar_kit(self, prefixo, saida):
        self.chamadas.append(("preparar_kit", prefixo))
        saida.mkdir(parents=True, exist_ok=True)
        itens = {}
        for p in g.PROMPTS:
            nome = f"{prefixo}-{p}"
            escreve(saida / f"{nome}.json", comando(self.textos[p]))
            escreve(saida / f"{nome}.recibo.json", {"entrada_id": nome})
            itens[f"{nome}.json"] = {"hash_corpo": "x"}
        if self.meta_ok:
            escreve(saida / "meta.json", {"fonte_nome": "F", "itens": itens})

    def publicar(self, entrada, caminhos, mensagem):
        self.chamadas.append(("publicar", list(caminhos), mensagem))

    def abrir_issue(self, titulo):
        self.chamadas.append(("abrir_issue", titulo))
        return "2026-12-02T12:01:00Z"

    def esperar_resposta(self, eng_id):
        self.chamadas.append(("esperar_resposta", eng_id))
        return self.resposta

    def sincronizar(self, entrada):
        self.chamadas.append(("sincronizar",))


def relatorio_ok(prefixo, nome):
    return {"prefixo": prefixo, "veredito": "N1_NAO_PROVADO", "itens": {f"{nome}.json": {"estado": "CONFERIDA", "conferencia": None, "codigo_parada": None}}}


@isolado
class IdentidadeDoPromptTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.e = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def test_mesmo_texto_com_nomes_diferentes_tem_a_mesma_identidade(self):
        rodada(self.e, "n1h"); rodada(self.e, "n1i")
        a, b = c._prompt_sha(self.e, "n1h-fonte"), c._prompt_sha(self.e, "n1i-fonte")
        self.assertEqual(a, b)
        self.assertEqual(a, hashlib.sha256(TEXTO["fonte"].encode()).hexdigest())

    def test_so_a_versao_vigente_entra_na_amostra_e_as_antigas_sao_listadas(self):
        antigo = {p: t.replace("v2", "v1") for p, t in TEXTO.items()}
        rodada(self.e, "n1f", antigo, com_tempos=False); rodada(self.e, "n1g", antigo, com_tempos=False)
        rodada(self.e, "n1h"); rodada(self.e, "n1i")
        self.assertEqual({i["rodada"] for i in c.ler_execucoes(self.e)}, {"n1h", "n1i"})
        self.assertEqual(c.rodadas_excluidas(self.e), ["n1f", "n1g"])

    def test_ordem_das_rodadas_vale_o_comprimento_do_prefixo_antes_do_alfabeto(self):
        # "n1aa" vem DEPOIS de "n1z" (alfabeticamente viria antes): a versão vigente é a da rodada n1aa
        rodada(self.e, "n1z", {p: t.replace("v2", "v1") for p, t in TEXTO.items()})
        rodada(self.e, "n1aa")
        self.assertEqual({i["rodada"] for i in c.ler_execucoes(self.e)}, {"n1aa"})
        self.assertEqual(c.rodadas_excluidas(self.e), ["n1z"])

    def test_item_vigente_sem_horario_faz_o_decisor_parar(self):
        rodada(self.e, "n1h", com_tempos=False)
        acao = c.decidir_proxima(self.e, AGORA)
        self.assertEqual(acao["acao"], "PARAR")

    def test_texto_de_prompt_ilegivel_nao_quebra_e_nao_vira_versao_vigente(self):
        rodada(self.e, "n1h")
        (self.e / "comandos" / "validados" / "n1h-fonte.json").write_text("{nao e json", encoding="utf-8")
        self.assertIsNone(c._prompt_sha(self.e, "n1h-fonte"))
        self.assertEqual(len(c.ler_execucoes(self.e)), 3)

    def test_historico_real_n1h_a_n1j_tem_horarios_e_decisor_executa(self):
        for k, pre in enumerate(("n1h", "n1i", "n1j")):
            rodada(self.e, pre, hora=f"2026-11-{28 + k}T10:00:00Z")
            tempos = json.loads((self.e / c.N1X / pre / "execucoes.json").read_text())
            tempos = {n: {**v, "em": f"2026-11-{28 + k}T10:0{i}:00Z"} for i, (n, v) in enumerate(tempos.items())}
            escreve(self.e / c.N1X / pre / "execucoes.json", tempos)
        acao = c.decidir_proxima(self.e, AGORA)
        self.assertEqual(acao["acao"], "EXECUTAR", acao)
        self.assertIn(acao["prompt"], g.PROMPTS)

    def test_id_novo_nunca_repete_id_de_rodada_de_versao_antiga(self):
        antigo = {p: t.replace("v2", "v1") for p, t in TEXTO.items()}
        rodada(self.e, "n1f", antigo, com_tempos=False)  # ids eng-9000 a eng-9002 já usados, mas fora da amostra
        rodada(self.e, "n1h")
        acao = c.decidir_proxima(self.e, AGORA)
        self.assertEqual(acao["acao"], "EXECUTAR", acao)
        self.assertNotIn(acao["eng_id"], {"eng-9000", "eng-9001", "eng-9002"})

    def test_sem_limites_o_decisor_para(self):
        rodada(self.e, "n1h")
        vazio = tempfile.TemporaryDirectory(); self.addCleanup(vazio.cleanup)
        self.assertEqual(c.decidir_proxima(self.e, AGORA, root=Path(vazio.name))["acao"], "PARAR")


@isolado
class ExecutarTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.e, self.kit = Path(self.tmp.name) / "entrada", Path(self.tmp.name) / "kit"
        self.e.mkdir()
        rodada(self.e, "n1j")
        self.acao = {"acao": "EXECUTAR", "prompt": "fonte", "eng_id": "eng-9007"}

    def rodar(self, ops=None, acao=None):
        ops = ops or OpsFalsa()
        return ops, c.executar(self.e, acao or self.acao, ops, kit_dir=self.kit)

    def test_caminho_feliz_grava_so_o_comando_escolhido_e_confere_por_codigo(self):
        with mock.patch.object(c.canal_n1x, "conferir_rodada", side_effect=lambda e, p: relatorio_ok(p, f"{p}-fonte")):
            ops, r = self.rodar()
        self.assertEqual((r["prefixo"], r["nome"], r["estado"]), ("n1k", "n1k-fonte", "CONFERIDA"))
        meta = json.loads((self.e / c.N1X / "n1k" / "meta.json").read_text())
        self.assertEqual(list(meta["itens"]), ["n1k-fonte.json"])
        self.assertEqual(json.loads((self.e / c.N1X / "n1k" / "ids.json").read_text()), {"n1k-fonte": "eng-9007"})
        tempos = json.loads((self.e / c.N1X / "n1k" / "execucoes.json").read_text())["n1k-fonte"]
        self.assertEqual((tempos["em"], tempos["resposta_em"], tempos["origem"]), ("2026-12-02T12:01:00Z", "2026-12-02T12:03:00Z", "issues_do_github"))
        self.assertTrue((self.e / "comandos" / "validados" / "n1k-fonte.json").is_file())
        self.assertTrue((self.e / "comandos" / "recibos" / "n1k-fonte.json").is_file())
        self.assertFalse((self.e / "comandos" / "validados" / "n1k-contraprova.json").exists())  # só UM comando por execução
        ordem = [x[0] for x in ops.chamadas]
        self.assertEqual(ordem, ["preparar_kit", "publicar", "abrir_issue", "esperar_resposta", "sincronizar", "publicar"])  # comando antes da issue; sincroniza antes de conferir
        self.assertTrue(any("n1k-fonte eng-9007" in x[1] for x in ops.chamadas if x[0] == "abrir_issue"))

    def test_sem_resposta_no_tempo_grava_pendente_e_o_decisor_manda_esperar(self):
        ops, r = self.rodar(OpsFalsa(resposta=None))
        self.assertEqual(r["estado"], "PENDENTE")
        self.assertNotIn("sincronizar", [x[0] for x in ops.chamadas])
        reg = json.loads((self.e / c.N1X / "n1k" / "registro.json").read_text())["itens"]["n1k-fonte.json"]
        self.assertEqual((reg["estado"], reg["pedido_eng"]), ("PENDENTE", "eng-9007"))
        tempos = json.loads((self.e / c.N1X / "n1k" / "execucoes.json").read_text())
        self.assertIsNone(tempos["n1k-fonte"]["resposta_em"])
        self.assertEqual(c.decidir_proxima(self.e, datetime(2026, 12, 2, 12, 30, tzinfo=timezone.utc))["acao"], "ESPERAR")

    def test_conferencia_real_sem_fonte_nao_quebra_e_nao_inventa_estado(self):
        ops, r = self.rodar()  # sem comandos/fontes no entrada sintético: o conferidor devolve SEM_FONTE
        self.assertEqual(r["veredito"], "SEM_FONTE")
        self.assertIsNone(r["estado"])

    def test_so_a_acao_executar_executa(self):
        for ruim in (None, "EXECUTAR", {}, {"acao": "ESPERAR"}, {"acao": "PARAR", "motivo": "x"}, {"acao": "CONCLUIR"}):
            with self.subTest(ruim=ruim):
                ops = OpsFalsa()
                with self.assertRaises(c.ChamadorErro):
                    c.executar(self.e, ruim, ops, kit_dir=self.kit)
                self.assertEqual(ops.chamadas, [])

    def test_esperar_e_parar_com_campos_validos_tambem_nao_executam(self):
        for acao in ("ESPERAR", "PARAR", "CONCLUIR"):
            with self.subTest(acao=acao):
                ops = OpsFalsa()
                with self.assertRaisesRegex(c.ChamadorErro, "só a ação EXECUTAR"):
                    c.executar(self.e, {"acao": acao, "prompt": "fonte", "eng_id": "eng-9007"}, ops, kit_dir=self.kit)
                self.assertEqual(ops.chamadas, [])

    def test_acao_malformada_e_recusada_antes_de_qualquer_efeito(self):
        for ruim in ({"acao": "EXECUTAR", "prompt": "outro", "eng_id": "eng-9007"}, {"acao": "EXECUTAR", "prompt": "fonte", "eng_id": "eng-0011"},
                     {"acao": "EXECUTAR", "prompt": "fonte", "eng_id": None}, {"acao": "EXECUTAR", "prompt": "fonte", "eng_id": "eng-9007; rm"}, {"acao": "EXECUTAR"}):
            with self.subTest(ruim=ruim):
                ops = OpsFalsa()
                with self.assertRaises(c.ChamadorErro):
                    c.executar(self.e, ruim, ops, kit_dir=self.kit)
                self.assertEqual(ops.chamadas, [])

    def test_nao_sobrescreve_destino_existente(self):
        with mock.patch.object(c, "proximo_prefixo", return_value="n1j"):  # força colisão com a rodada n1j já gravada
            ops = OpsFalsa()
            antes = (self.e / "comandos" / "validados" / "n1j-fonte.json").read_bytes()
            with self.assertRaisesRegex(c.ChamadorErro, "já existe"):
                c.executar(self.e, self.acao, ops, kit_dir=self.kit)
        self.assertEqual((self.e / "comandos" / "validados" / "n1j-fonte.json").read_bytes(), antes)
        self.assertNotIn("publicar", [x[0] for x in ops.chamadas])

    def test_prompt_diferente_da_versao_vigente_nao_executa_nem_grava(self):
        ops = OpsFalsa(textos={p: t + " alterado" for p, t in TEXTO.items()})
        with self.assertRaisesRegex(c.ChamadorErro, "versão vigente"):
            c.executar(self.e, self.acao, ops, kit_dir=self.kit)
        self.assertFalse((self.e / c.N1X / "n1k").exists())
        self.assertNotIn("publicar", [x[0] for x in ops.chamadas])
        self.assertNotIn("abrir_issue", [x[0] for x in ops.chamadas])

    def test_kit_sem_meta_nao_grava(self):
        ops = OpsFalsa(meta_ok=False)
        with self.assertRaisesRegex(c.ChamadorErro, "meta.json"):
            c.executar(self.e, self.acao, ops, kit_dir=self.kit)
        self.assertFalse((self.e / c.N1X / "n1k").exists())

    def test_meta_reduzida_recusa_comando_fora_do_kit_e_nao_altera_o_original(self):
        meta = {"fonte_nome": "F", "itens": {"a.json": {"h": 1}, "b.json": {"h": 2}}}
        self.assertEqual(c.meta_reduzida(meta, "a.json")["itens"], {"a.json": {"h": 1}})
        self.assertEqual(len(meta["itens"]), 2)
        with self.assertRaises(c.ChamadorErro):
            c.meta_reduzida(meta, "z.json")

    def test_proximo_prefixo_pula_os_usados_em_rodadas_e_em_validados(self):
        self.assertEqual(c.proximo_prefixo(self.e), "n1k")
        escreve(self.e / "comandos" / "validados" / "n1k-fonte.json", comando("x"))
        self.assertEqual(c.proximo_prefixo(self.e), "n1l")

    def test_proximo_prefixo_nao_reaproveita_lacuna_antiga(self):
        rodada(self.e, "n1b")  # n1b e n1j usados: a lacuna n1a..n1i não volta
        self.assertEqual(c.proximo_prefixo(self.e), "n1k")


@isolado
class PassoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.e, self.kit = Path(self.tmp.name) / "entrada", Path(self.tmp.name) / "kit"
        self.e.mkdir()
        rodada(self.e, "n1j")

    def test_ensaio_so_sincroniza_e_decide_sem_executar(self):
        ops = OpsFalsa()
        r = c.passo(self.e, ops, kit_dir=self.kit, agora=AGORA)
        self.assertFalse(r["executado"])
        self.assertEqual(r["decisao"]["acao"], "EXECUTAR")
        self.assertEqual([x[0] for x in ops.chamadas], ["sincronizar"])
        self.assertFalse((self.e / c.N1X / "n1k").exists())

    def test_efetivar_executa_uma_vez_a_ordem_do_decisor(self):
        ops = OpsFalsa()
        with mock.patch.object(c.canal_n1x, "conferir_rodada", side_effect=lambda e, p: relatorio_ok(p, f"{p}-{r_prompt[0]}")) as _:
            r_prompt = []
            acao = c.decidir_proxima(self.e, AGORA)
            r_prompt.append(acao["prompt"])
            r = c.passo(self.e, ops, kit_dir=self.kit, agora=AGORA, efetivar=True)
        self.assertTrue(r["executado"])
        self.assertEqual(r["resultado"]["eng_id"], acao["eng_id"])
        self.assertEqual([x[0] for x in ops.chamadas].count("abrir_issue"), 1)

    def test_efetivar_nao_executa_quando_o_decisor_manda_esperar_ou_parar(self):
        ops = OpsFalsa()
        r = c.passo(self.e, ops, kit_dir=self.kit, agora=datetime(2026, 12, 1, 10, 4, tzinfo=timezone.utc), efetivar=True)  # 2 min depois da última: intervalo mínimo
        self.assertFalse(r["executado"])
        self.assertEqual(r["decisao"]["acao"], "ESPERAR")
        self.assertEqual([x[0] for x in ops.chamadas], ["sincronizar"])
        r = c.passo(self.e, ops, kit_dir=self.kit, agora=AGORA, root=Path(self.tmp.name), efetivar=True)  # sem limites aprovados
        self.assertEqual(r["decisao"]["acao"], "PARAR")
        self.assertFalse(r["executado"])


class Resultado:
    def __init__(self, saida="", codigo=0):
        self.stdout, self.returncode = saida, codigo


class ExecutorFalso:
    def __init__(self, respostas=None):
        self.chamadas, self.respostas = [], respostas or {}

    def __call__(self, args, **kw):
        self.chamadas.append(list(args))
        for chave, valor in self.respostas.items():
            if chave in " ".join(args):
                return valor if isinstance(valor, Resultado) else valor.pop(0) if isinstance(valor, list) else Resultado(valor)
        return Resultado("")


@isolado
class OperacoesReaisTest(unittest.TestCase):
    def ops(self, ex, **kw):
        return c.OperacoesReais(root=ROOT, run=ex, dormir=lambda s: None, **kw)

    def test_publicar_faz_add_commit_push_e_confere_o_remoto(self):
        ex = ExecutorFalso({"rev-parse --abbrev-ref": "main\n", "rev-parse HEAD": "abc123\n", "ls-remote": "abc123\trefs/heads/main\n"})
        self.ops(ex).publicar(Path("/e"), ["a.json", "b.json"], "msg")
        comandos = [" ".join(x) for x in ex.chamadas]
        self.assertTrue(comandos[0].endswith("add -- a.json b.json"))
        self.assertTrue(any(x.endswith('commit -m msg') for x in comandos))
        self.assertTrue(any(x.endswith("push origin HEAD") for x in comandos))

    def test_publicar_recusa_quando_o_remoto_nao_tem_o_commit(self):
        ex = ExecutorFalso({"rev-parse --abbrev-ref": "main\n", "rev-parse HEAD": "abc123\n", "ls-remote": "ffffff\trefs/heads/main\n"})
        with self.assertRaisesRegex(c.ChamadorErro, "leitura de volta"):
            self.ops(ex).publicar(Path("/e"), ["a.json"], "msg")

    def test_publicar_recusa_quando_o_remoto_nao_responde(self):
        ex = ExecutorFalso({"rev-parse --abbrev-ref": "main\n", "rev-parse HEAD": "abc123\n", "ls-remote": ""})
        with self.assertRaises(c.ChamadorErro):
            self.ops(ex).publicar(Path("/e"), ["a.json"], "msg")

    def test_falha_de_comando_vira_chamador_erro_sem_vazar_saida(self):
        ex = ExecutorFalso({"add --": Resultado("SEGREDO", 1), "rev-parse --abbrev-ref": "main\n", "rev-parse HEAD": "abc\n", "ls-remote": "abc\trefs/heads/main\n"})
        with self.assertRaises(c.ChamadorErro) as cm:
            self.ops(ex).publicar(Path("/e"), ["a.json"], "msg")
        self.assertNotIn("SEGREDO", str(cm.exception))

    def test_abrir_issue_devolve_o_horario_do_github(self):
        ex = ExecutorFalso({"issues": "2026-12-02T12:01:00Z\n"})
        self.assertEqual(self.ops(ex).abrir_issue("N1X n1k-fonte eng-9007"), "2026-12-02T12:01:00Z")
        self.assertIn("title=N1X n1k-fonte eng-9007", ex.chamadas[0])

    def test_esperar_resposta_acha_na_segunda_sondagem(self):
        ex = ExecutorFalso({"issues": [Resultado(""), Resultado("2026-12-02T12:03:00Z\n")]})
        self.assertEqual(self.ops(ex).esperar_resposta("eng-9007"), "2026-12-02T12:03:00Z")
        self.assertEqual(len(ex.chamadas), 2)

    def test_esperar_resposta_estoura_o_tempo_e_devolve_none(self):
        ex = ExecutorFalso({"issues": Resultado("")})
        self.assertIsNone(self.ops(ex, espera_max_s=60, sondagem_s=20).esperar_resposta("eng-9007"))
        self.assertEqual(len(ex.chamadas), 4)  # 0, 20, 40 e 60 segundos

    def test_preparar_kit_usa_o_arquivo_de_propostas_do_repositorio(self):
        ex = ExecutorFalso()
        self.ops(ex).preparar_kit("n1k", Path("/k"))
        linha = " ".join(ex.chamadas[0])
        self.assertIn("--prefixo n1k", linha)
        self.assertIn("propostas_tutor_n1h.json", linha)

    def test_sincronizar_so_avanca_em_fast_forward(self):
        ex = ExecutorFalso()
        self.ops(ex).sincronizar(Path("/e"))
        self.assertEqual(ex.chamadas[0][-2:], ["pull", "--ff-only"])


if __name__ == "__main__":
    unittest.main()

class PromptsAprovadosTest(unittest.TestCase):
    """PTE-12: trocar o prompt de um tipo só com a aprovação dele (por hash); a aprovação reinicia a amostra do tipo. Dados SINTÉTICOS."""
    NOVO = "PROMPT FONTE v3"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.e, self.kit, self.root = base / "entrada", base / "kit", base / "repo"
        (self.root / "config").mkdir(parents=True)
        self.e.mkdir()
        rodada(self.e, "n1j")
        self.sha = hashlib.sha256(self.NOVO.encode("utf-8")).hexdigest()

    def aprova(self, **mut):
        a = {"prompt": "fonte", "sha256": self.sha, "propostas": "config/propostas_x.json", "aprovado_por": "proprietario", "aprovado_em": "2026-12-02"}
        a.update(mut)
        (self.root / c.APROVADOS).write_text(json.dumps({"aprovados": [a]}), encoding="utf-8")

    def test_sem_arquivo_nada_muda(self):
        self.assertEqual(c.prompts_aprovados(self.root), {})
        self.assertEqual(len(c.ler_execucoes(self.e, self.root)), 3)

    def test_aprovacao_reinicia_a_amostra_so_do_tipo_aprovado(self):
        self.aprova()
        tipos = sorted(i["prompt"] for i in c.ler_execucoes(self.e, self.root))
        self.assertEqual(tipos, ["contraprova", "questao"])  # a fonte antiga saiu da conta; os outros tipos seguem
        self.assertEqual(c.rodadas_excluidas(self.e, self.root), ["n1j"])

    def test_executa_so_o_prompt_aprovado(self):
        self.aprova()
        ops = OpsFalsa(textos={**TEXTO, "fonte": self.NOVO})
        with mock.patch.object(c.canal_n1x, "conferir_rodada", side_effect=lambda e, p: relatorio_ok(p, f"{p}-fonte")):
            r = c.executar(self.e, {"acao": "EXECUTAR", "prompt": "fonte", "eng_id": "eng-9007"}, ops, kit_dir=self.kit, root=self.root)
        self.assertEqual(r["estado"], "CONFERIDA")

    def test_prompt_antigo_e_recusado_depois_da_aprovacao(self):
        self.aprova()
        ops = OpsFalsa()  # texto antigo da fonte
        with self.assertRaisesRegex(c.ChamadorErro, "versão vigente"):
            c.executar(self.e, {"acao": "EXECUTAR", "prompt": "fonte", "eng_id": "eng-9007"}, ops, kit_dir=self.kit, root=self.root)
        self.assertNotIn("publicar", [x[0] for x in ops.chamadas])

    def test_prompt_novo_sem_aprovacao_e_recusado(self):
        ops = OpsFalsa(textos={**TEXTO, "fonte": self.NOVO})
        with self.assertRaisesRegex(c.ChamadorErro, "versão vigente"):
            c.executar(self.e, {"acao": "EXECUTAR", "prompt": "fonte", "eng_id": "eng-9007"}, ops, kit_dir=self.kit, root=self.root)

    def test_aprovacao_malformada_falha_fechada(self):
        for mut in ({"aprovado_por": "orquestrador"}, {"sha256": "A" * 64}, {"sha256": "a" * 63}, {"prompt": "outro"}, {"aprovado_em": "ontem"},
                    {"propostas": "../x.json"}, {"propostas": "/etc/x.json"}, {"propostas": "config/x.txt"}):
            with self.subTest(mut=mut):
                self.aprova(**mut)
                with self.assertRaises(c.ChamadorErro):
                    c.prompts_aprovados(self.root)
                with self.assertRaises(c.ChamadorErro):
                    c.ler_execucoes(self.e, self.root)
        (self.root / c.APROVADOS).write_text("{", encoding="utf-8")
        with self.assertRaises(c.ChamadorErro):
            c.prompts_aprovados(self.root)

    def test_kit_usa_o_arquivo_de_propostas_aprovado_e_recusa_conflito(self):
        ex = ExecutorFalso({})
        ops = c.OperacoesReais(root=self.root, run=ex, dormir=lambda s: None)
        self.assertEqual(ops._propostas_vigentes(), "config/propostas_tutor_n1h.json")
        self.aprova()
        self.assertEqual(ops._propostas_vigentes(), "config/propostas_x.json")
        lista = [{"prompt": "fonte", "sha256": self.sha, "propostas": "config/a.json", "aprovado_por": "proprietario", "aprovado_em": "2026-12-02"},
                 {"prompt": "questao", "sha256": self.sha, "propostas": "config/b.json", "aprovado_por": "proprietario", "aprovado_em": "2026-12-02"}]
        (self.root / c.APROVADOS).write_text(json.dumps({"aprovados": lista}), encoding="utf-8")
        with self.assertRaisesRegex(c.ChamadorErro, "diferentes"):
            ops._propostas_vigentes()


class ArquivosRealesDoPte12Test(unittest.TestCase):
    def test_propostas_do_pte12_carregam_e_so_a_fonte_mudou(self):
        import zapia_n1_prep as prep
        novo, _ = prep.carregar_propostas(str(ROOT / "config" / "propostas_tutor_pte12.json"))
        velho, _ = prep.carregar_propostas(str(ROOT / "config" / "propostas_tutor_n1h.json"))
        difere = sorted(k for k in novo if novo[k] != velho[k])
        self.assertEqual(difere, ["n1-fonte.json"])
        self.assertEqual({k for k in novo[difere[0]] if novo[difere[0]][k] != velho[difere[0]][k]}, {"exigencia_fonte", "formato_saida"})

    def test_hash_do_texto_da_fonte_do_pte12_bate_com_o_registrado_e_aprovacao_real_confere(self):
        import notebook_prompt_validator as npv
        d = json.loads((ROOT / "config" / "propostas_tutor_pte12.json").read_text(encoding="utf-8"))
        sha = hashlib.sha256(npv.validar(d["itens"][0]["prompt"]).texto.encode("utf-8")).hexdigest()
        self.assertIn(sha, json.loads((ROOT / c.APROVADOS).read_text(encoding="utf-8"))["_nota"])
        for tipo, a in c.prompts_aprovados(ROOT).items():  # vazio até ele confirmar; se preenchido, o hash aprovado precisa ser o do texto do arquivo
            self.assertEqual((tipo, a["sha256"]), ("fonte", sha))
