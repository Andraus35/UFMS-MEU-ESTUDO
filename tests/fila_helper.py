"""Auxiliar ÚNICO dos testes que fixam a fila (A15 da auditoria de 29/11/2026; unificação de 30/11/2026).

Antes, seis arquivos repetiam listas exatas do `next_task`; toda mudança de fila exigia tocar vários. Agora a EXPECTATIVA da fila vive só aqui: ao fechar um item, edite este arquivo
(e a entrega do item). Os testes de e52 e de retomada importam daqui. A coerência com os blocos (`state/BLOCOS.json`) é conferida em `test_fila_blocos.py`.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PROXIMO_ESPERADO = None  # nenhum item LIVRE: PASSAGEM-AUDITORIA (E90), PP-14 (E74) e PP-17 (E77) entregues em 30/11/2026; o bloco 4 tem os quatro itens entregues (PP-16 = E76) e falta só a validação (E88); E82, E83, E83A e E84 entregues
PENDENTES_ESPERADOS = ["PJ", "RT", "CM", "ZAPIA-LIGAR", "S22-PROVA-MIN", "PONTE-PROVA", "PP-01", "PP-05", "PP-06", "PP-07", "PP-08", "PP-09", "PP-10", "PP-11", "PP-12",
                       "PP-15"]
BLOQUEADOS_ESPERADOS = ["PJ", "ZAPIA-LIGAR", "S22-PROVA-MIN", "PONTE-PROVA", "PP-01", "PP-05", "PP-06", "PP-07", "PP-10", "PP-11", "PP-12", "PP-15"]


def fila_real() -> dict:
    """Saída real de `scripts/next_task.py` (seção `fila`)."""
    saida = subprocess.run([sys.executable, "scripts/next_task.py"], cwd=ROOT, capture_output=True, text=True, timeout=60)
    return json.loads(saida.stdout)["fila"]


def id_do_proximo(fila: dict):
    """Id do 1º item livre da fila, ou None quando não há nenhum (tudo que resta espera insumo do proprietário)."""
    return (fila.get("proximo") or {}).get("id")
