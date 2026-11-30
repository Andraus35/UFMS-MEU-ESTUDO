"""E52: o ponto de retomada de 27 e 28/11/2026 existe, está visível no HANDOFF, traz o que a próxima sessão precisa e a fila tem os itens com o que os bloqueia."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = (ROOT / "docs/governanca/E52_RETOMADA_PROXIMA_SESSAO_20261128.md").read_text(encoding="utf-8")
HANDOFF = (ROOT / "memory/HANDOFF.md").read_text(encoding="utf-8")
WORKFLOW = json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(ROOT / "scripts"))
import canal_engenharia as ce  # noqa: E402


class RetomadaE52Test(unittest.TestCase):
    def test_o_handoff_aponta_para_o_registro_no_inicio_e_arquiva_os_blocos_antigos(self):
        i = HANDOFF.index("E52_RETOMADA_PROXIMA_SESSAO_20261128.md")
        self.assertLess(i, 4500)  # visível no começo do arquivo lido no START
        self.assertIn("LEITURA OBRIGATÓRIA DA PRÓXIMA SESSÃO", HANDOFF[i - 100:i])
        self.assertLess(i, HANDOFF.index("E46_RETOMADA_PROXIMA_SESSAO_20261125_26.md"))
        arq = (ROOT / "docs/governanca/ARQUIVO_HANDOFF_SESSAO_20261125_26.md").read_text(encoding="utf-8")
        for trecho in ("LOTE PROMPT-NOTEBOOK-C1", "LOTE KIT-N1-C1", "DECISÃO C1"):
            self.assertIn(trecho, arq)
            self.assertNotIn("**" + trecho, HANDOFF)

    def test_o_registro_traz_estado_rodadas_decisoes_atos_e_ordem(self):
        for trecho in ("206306492cb6dbc7002bf7e2c26a81ffa86eee11", "#213", "9f622bbf", "v10", "--prompt-hook", "eng-0005", "operawao", "HTTP 403", "Issues: Read and write",
                       "config/rotina_despertar_prompt.txt", "666d66c7a200be9ca2ac75c42d10a5509b398ab1b02c573f0397b3901a90dda7", "Criar a tarefa S22", "NÃO fechar nem comentar",
                       "revogação é ato dele", "__pycache__", "git merge -s ours", "orquestrador único", "RM-08", "ENG-V10-HOOK", "ENG-DESPERTAR",
                       "RODADA-NO-START", "intercambiáveis", "Dê o prompt completo ao proprietário em toda resposta"):
            self.assertIn(trecho, DOC, trecho)

    def test_a_auditoria_registra_as_lacunas_corrigidas_e_o_desvio_dos_hooks(self):
        for trecho in ("E45-CORRETOR está FEITO", "Não reabrir", "emenda a D-26", "elegibilidade", "0,7%", "PARAMS_DADO_PESSOAL", "2bef6d04", "P9 (aviso de 04/12/2026)",
                       "um token fino novo", "desvio declarado", "hooks/before_write.py", "Auditoria de fim de sessão"):
            self.assertIn(trecho, DOC, trecho)
        self.assertNotIn("**E45-CORRETOR** seguem as filas", DOC)

    def test_o_e49_conta_as_rodadas_ate_a_eng_0007(self):
        e49 = (ROOT / "docs/governanca/E49_CANAL_ENGENHARIA_ZAPIA.md").read_text(encoding="utf-8")
        self.assertIn("`eng-0001` a `eng-0007`", e49)

    def test_a_fila_tem_os_tres_itens_novos_com_bloqueio_e_dependencia(self):
        fila = {i["id"]: i for i in WORKFLOW["work_queue"]}
        legado = [i["id"] for i in WORKFLOW["work_queue"]]
        legado = legado[:legado.index("CANAL-H3-OBSERVAR")]  # os itens CANAL-* e PP-xx (29/11/2026) vêm depois do legado
        self.assertEqual(legado[-5:-1], ["ENG-V10-HOOK", "ENG-DESPERTAR", "RODADA-NO-START", "FILTRO-HASH-CPF"])  # o último é o N1-RODADA-5 (n1d, 28/11/2026)
        self.assertTrue((ROOT / fila["ENG-V10-HOOK"]["deliverable"]).exists())  # E53 (28/11/2026): provado
        self.assertEqual(fila["ENG-DESPERTAR"]["depends_on"], ["ENG-V10-HOOK"])
        self.assertEqual(fila["RODADA-NO-START"]["depends_on"], ["ENG-DESPERTAR"])
        for id_ in fila:
            if id_ in ("ZZ-NENHUM",):
                self.assertFalse((ROOT / fila[id_]["deliverable"]).exists(), id_)  # a entrega só existe quando o trabalho for feito
        for feito in ("ENG-V10-HOOK", "ENG-DESPERTAR", "RODADA-NO-START", "FILTRO-HASH-CPF"):
            self.assertTrue((ROOT / fila[feito]["deliverable"]).exists(), feito)  # E53, E54 e E55 (28/11/2026): feitos

    def test_o_proximo_item_liberado_e_o_do_n1_e_os_novos_ficam_bloqueados(self):
        saida = subprocess.run([sys.executable, "scripts/next_task.py"], cwd=ROOT, capture_output=True, text=True, timeout=60)
        fila = json.loads(saida.stdout)["fila"]
        self.assertEqual(fila["proximo"]["id"], "CANAL-C5-C6")  # 30/11/2026 (E84: HOOKS-SESSAO-VALIDAR entregue; falta só o C6) (decisao dele: validar os 2 hooks antes do C6); 29/11/2026 (E82: CANAL-H3-OBSERVAR entregue, H3 observado): 1ª tarefa da sessão nova (E81); PP-02 e PP-03 entregues (E63 e E64); a n1e fechou o N1-RODADA-5 (E60_N1_RODADA_5, 29/11/2026); o próximo liberado é o hook v7 da fila da ponte
        self.assertNotIn("ENG-V10-HOOK", [b["id"] for b in fila["bloqueados"]])  # provado (E53)

    def test_o_workflow_cabe_no_limite_do_start(self):
        tam = len((ROOT / "state/WORKFLOW.json").read_bytes())
        self.assertLess(tam, 64 * 1024, tam)  # o START recusa documento acima de 64 KiB: arquive antes de crescer

    def test_o_prompt_de_atualizacao_do_hook_sai_do_codigo(self):
        self.assertIn("INICIO " + ce.hook_engenharia(ce.REPO_ENTRADA) + " FIM", ce.prompt_atualizar_hook(ce.REPO_ENTRADA))



class RetomadaE56Test(unittest.TestCase):
    def test_o_handoff_aponta_para_o_e56_antes_do_e52(self):
        h = (ROOT / "memory/HANDOFF.md").read_text(encoding="utf-8")
        self.assertLess(h.index("E56_RETOMADA_PROXIMA_SESSAO_20261128_B.md"), h.index("E52_RETOMADA_PROXIMA_SESSAO_20261128.md"))

    def test_o_e56_traz_estado_pendencias_ordem_e_armadilhas(self):
        d = (ROOT / "docs/governanca/E56_RETOMADA_PROXIMA_SESSAO_20261128_B.md").read_text(encoding="utf-8")
        for trecho in ("811440ed8b26eb035059d8023e6bdab0f4758fb3", "2c1b53db6ddfa11d42350293f91ad7bcc919f77f", "FILTRO-HASH-CPF", "privado_issues", "claude/adoring-turing-*", "Autor = Andraus35",
                       "Revogar o anexo é ato do proprietário", "git merge -s ours", "≤ 3950", "sem diferenças", "N1-RODADA-4", "S22-PROVA-MIN",
                       "Por onde começar", "PR #222", "#223", "N1_PREFIXO", "Review request", "31/07/2027", "n1d", "E48_N1_RODADA_4_PREPARO.md",
                       "Decisões do proprietário de 28/11/2026", "aceitar `items` como único sinônimo", "sonda_zapia_issues.sh", "excluídos por ele"):
            self.assertIn(trecho, d, trecho)

    def test_p8_registra_que_o_entrada_voltou_ao_app(self):
        p8 = next(i for i in WORKFLOW["owner_priorities"] if i["id"] == "P8")
        self.assertIn("VOLTOU ao Claude GitHub App", p8["nota"])


class PendenciasE57Test(unittest.TestCase):
    def test_o_e57_lista_os_blocos_e_as_pendencias_discutidas(self):
        d = (ROOT / "docs/governanca/E57_PENDENCIAS_PARA_ABRIR_NA_PROXIMA_SESSAO.md").read_text(encoding="utf-8")
        for trecho in ("Bloco A", "Bloco B", "Bloco C", "Bloco D", "Bloco E", "Mesclar o PR #223", "Review request", "Revogar o anexo", "rodada `n1d`", "2bef6d04",
                       "branch `claude/", "Filtro de autor", "Ativação perdida", "items", "RODADA-NO-START", "D-26", "secret scanning", "CODEOWNERS", "PJ", "S22-PROVA-MIN",
                       "Criar a tarefa S22", "RM-08", "(Recomendado)", "PERGUNTAS.json", "AskUserQuestion", "diagnostico-n1-descartavel"):
            self.assertIn(trecho, d, trecho)

    def test_handoff_e_e56_apontam_para_o_e57(self):
        h = (ROOT / "memory/HANDOFF.md").read_text(encoding="utf-8")
        e56 = (ROOT / "docs/governanca/E56_RETOMADA_PROXIMA_SESSAO_20261128_B.md").read_text(encoding="utf-8")
        self.assertIn("E57_PENDENCIAS_PARA_ABRIR_NA_PROXIMA_SESSAO.md", h)
        self.assertIn("E57_PENDENCIAS_PARA_ABRIR_NA_PROXIMA_SESSAO.md", e56)

if __name__ == "__main__":
    unittest.main()
