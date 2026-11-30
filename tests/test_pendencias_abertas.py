"""Registro versionado de passagem entre sessões (memory/PENDENCIAS_ABERTAS.md), 30/11/2026: nada que a sessão cedente deixou sem resolver pode se perder."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = (ROOT / "memory/PENDENCIAS_ABERTAS.md").read_text(encoding="utf-8")
HANDOFF = (ROOT / "memory/HANDOFF.md").read_text(encoding="utf-8")
WORKFLOW = json.loads((ROOT / "state/WORKFLOW.json").read_text(encoding="utf-8"))
BLOCOS = json.loads((ROOT / "state/BLOCOS.json").read_text(encoding="utf-8"))


class PendenciasAbertasTest(unittest.TestCase):
    def test_tem_as_secoes_de_passagem(self):
        for sec in ("## 1. Decisões e perguntas adiadas", "## 2. Atos do proprietário", "## 3. Limites e o que NÃO está provado", "## 4. Riscos e saneamento",
                    "## 5. Pedido do proprietário (30/11/2026) para o hook de contexto"):
            self.assertIn(sec, DOC, sec)

    def test_cada_ato_do_proprietario_pendente_esta_registrado(self):
        pend = [o for o in WORKFLOW["owner_priorities"] if o["estado"] == "pendente"]
        self.assertTrue(pend)
        for o in pend:
            self.assertIn(o["id"], DOC, o["id"])  # P11 e P12
        for item in ("PP-01", "PP-05", "PP-06", "PP-12", "PP-15", "PP-16", "S22"):
            self.assertIn(item, DOC, item)

    def test_o_item_da_fila_do_hook_existe_e_esta_no_bloco_4(self):
        item = next(i for i in WORKFLOW["work_queue"] if i["id"] == "PASSAGEM-AUDITORIA")
        self.assertEqual(item["deliverable"], "docs/governanca/E90_PASSAGEM_AUDITORIA.md")
        self.assertIn("PASSAGEM-AUDITORIA", DOC)
        b4 = next(b for b in BLOCOS["blocos"] if b["id"] == "B4-GOVERNANCA-PRIVACIDADE")
        self.assertNotIn("PASSAGEM-AUDITORIA", b4["itens"])  # E90 entregue em 30/11/2026: sai dos itens abertos do bloco; o gate G4.4 segue no bloco
        self.assertTrue((ROOT / item["deliverable"]).is_file())
        self.assertTrue(any("G4.4" in g and "PASSAGEM-AUDITORIA" in g for g in b4["gate"]))

    def test_o_handoff_aponta_para_o_registro_e_o_registro_nao_repete_a_fila(self):
        self.assertIn("memory/PENDENCIAS_ABERTAS.md", HANDOFF)
        self.assertIn("não repete", DOC)
        self.assertNotRegex(DOC, r"PP-(02|03|04|13)\b.*feito")  # não carrega item da fila como lista própria

    def test_limites_chave_continuam_registrados(self):
        for trecho in ("n = 1", "autorrelato", "despertar", "não observados", "claude_context_guard_install.py", "SINAL", "62,9 KB"):
            self.assertIn(trecho, DOC, trecho)

    def test_regra_permanente_de_entregar_o_prompt_no_chat(self):  # pedido dele de 30/11/2026
        self.assertIn("entregue ao proprietário o prompt da próxima sessão", DOC)
        self.assertIn("Entregar o prompt ao proprietário no chat", DOC)

    def test_so_vale_com_arquivos_que_existem(self):
        for caminho in re.findall(r"`((?:docs|state|scripts|memory)/[A-Za-z0-9_./-]+\.(?:md|json|py))`", DOC):
            if "E90_PASSAGEM_AUDITORIA" in caminho or "<" in caminho:
                continue  # a entrega do item só existe quando ele for feito
            self.assertTrue((ROOT / caminho).exists(), caminho)


if __name__ == "__main__":
    unittest.main()
