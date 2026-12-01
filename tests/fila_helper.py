"""Auxiliar ÚNICO dos testes que fixam a fila (A15 da auditoria de 29/11/2026; unificação de 30/11/2026).

Antes, seis arquivos repetiam listas exatas do `next_task`; toda mudança de fila exigia tocar vários. Agora a EXPECTATIVA da fila vive só aqui: ao fechar um item, edite este arquivo
(e a entrega do item). Os testes de e52 e de retomada importam daqui. A coerência com os blocos (`state/BLOCOS.json`) é conferida em `test_fila_blocos.py`.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PROXIMO_ESPERADO = None  # (01/12/2026: a auditoria não pôs itens na fila por falta de folga; o AUD-01 é o `proximo_planejado` em BLOCOS.json)  # (PEND-06 entregue (E94); nenhum item livre) antes: "PEND-06"  # (PEND-03 entregue (E93)) antes: "PEND-03"  # (PEND-04 entregue (E98)) antes: "PEND-04"  # (PEND-02 entregue (E92); a ordem dele é PEND-04 antes de PEND-03) antes: "PEND-02"  # (01/12/2026: PEND-01 ficou bloqueado pelo ato dele; o primeiro livre é a retificação nº 168) antes: "PEND-01"  # (30/11/2026, lote B-FILA-PENDENCIAS: o primeiro item livre é o ponto de entrada dos gates) antes: None  # nenhum item LIVRE: PASSAGEM-AUDITORIA (E90), PP-14 (E74) e PP-17 (E77) entregues em 30/11/2026; o bloco 4 tem os quatro itens entregues (PP-16 = E76) e falta só a validação (E88); E82, E83, E83A e E84 entregues
PENDENTES_ESPERADOS = ["PJ", "RT", "CM", "ZAPIA-LIGAR", "S22-PROVA-MIN", "PONTE-PROVA", "PP-01", "PP-05", "PP-06", "PP-07", "PP-08", "PP-09", "PP-12", "PEND-01", "PEND-05", "PEND-07", "PEND-08", "PEND-09"]
BLOQUEADOS_ESPERADOS = ["PJ", "ZAPIA-LIGAR", "S22-PROVA-MIN", "PONTE-PROVA", "PP-01", "PP-05", "PP-06", "PP-07", "PP-12", "PEND-01", "PEND-05", "PEND-08", "PEND-09"]


def fila_real() -> dict:
    """Saída real de `scripts/next_task.py` (seção `fila`)."""
    saida = subprocess.run([sys.executable, "scripts/next_task.py"], cwd=ROOT, capture_output=True, text=True, timeout=60)
    return json.loads(saida.stdout)["fila"]


def id_do_proximo(fila: dict):
    """Id do 1º item livre da fila, ou None quando não há nenhum (tudo que resta espera insumo do proprietário)."""
    return (fila.get("proximo") or {}).get("id")


def titulo_integral(item: dict) -> str:
    """Título completo de um item da fila: se o título foi encurtado com a marca ` … [arq-AAAAMMDD(b)]`, lê o texto integral da seção do id no arquivo
    `docs/governanca/ARQUIVO_TITULOS_WORKFLOW_<AAAAMMDD(B)>.md` (decisão do proprietário de 30/11/2026); sem a marca, devolve o próprio título."""
    import re
    achado = re.search(r" … \[arq-(\d{8}[bc]?)\]\s*$", item["title"])
    if not achado:
        return item["title"]
    arquivo = ROOT / "docs" / "governanca" / f"ARQUIVO_TITULOS_WORKFLOW_{achado.group(1).upper()}.md"
    secoes = dict(re.findall(r"### (\S+)\n\n(.*?)\n(?=\n###|\Z)", arquivo.read_text(encoding="utf-8"), flags=re.S))
    return secoes[item["id"]].strip()


def campo_integral(item: dict, campo: str, posicao: int = 0) -> str:
    """Texto integral de um campo de lista (`optional_inputs` ou `blocking_inputs`) de um item feito: se foi encurtado com ` … [arq-20261201]`, lê a seção
    `### <id>#<campo>#<posição>` de `docs/governanca/ARQUIVO_CAMPOS_WORKFLOW_20261201.md` (decisão do proprietário de 01/12/2026)."""
    import re
    texto = item[campo][posicao]
    if not re.search(r" … \[arq-20261201\]\s*$", texto):
        return texto
    arquivo = ROOT / "docs" / "governanca" / "ARQUIVO_CAMPOS_WORKFLOW_20261201.md"
    secoes = dict(re.findall(r"### (\S+)\n\n(.*?)\n(?=\n###|\Z)", arquivo.read_text(encoding="utf-8"), flags=re.S))
    return secoes[f"{item['id']}#{campo}#{posicao}"].strip()


def prioridade_integral(item: dict, campo: str) -> str:
    """Texto integral de `ato`, `destrava` ou `nota` de uma prioridade dele já feita: se foi encurtado com ` … [arq-20261201]`, lê a seção `### <id>#<campo>` de
    `docs/governanca/ARQUIVO_PRIORIDADES_WORKFLOW_20261201.md` (AUD-01, decisão do proprietário de 01/12/2026)."""
    import re
    texto = item[campo]
    if not re.search(r" … \[arq-20261201\]\s*$", texto):
        return texto
    arquivo = ROOT / "docs" / "governanca" / "ARQUIVO_PRIORIDADES_WORKFLOW_20261201.md"
    secoes = dict(re.findall(r"### (\S+)\n\n(.*?)\n(?=\n###|\Z)", arquivo.read_text(encoding="utf-8"), flags=re.S))
    return secoes[f"{item['id']}#{campo}"].strip()
