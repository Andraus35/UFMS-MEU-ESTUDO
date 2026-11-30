#!/usr/bin/env python3
"""Estado único das perguntas de fim de rodada (PP-17, E77): UM formato, UM leitor, UMA chave de comparação.

Antes, o hook (`.claude/hooks/perguntas_boas_praticas.py`) e o script (`scripts/registrar_perguntas.py`) montavam a string do estado cada um por si,
comparavam o TEXTO inteiro (título do item incluso) e aceitavam estados escritos à mão (`--estado`) ou com `None — None` (fila vazia): o que o script gravava
podia nunca ser igual ao que o hook lia, e a pergunta se repetia. Agora os dois usam este módulo:
  - `estado_da_fila(raiz)` monta o texto a partir de `scripts/next_task.py` do projeto (vazio se não puder ler);
  - `ler(texto)` devolve a chave `{tarefa, pr, estado, proximo}` ou None se o texto não está no formato (o script RECUSA gravar o que não lê);
  - `mesmo_estado(a, b)` compara só a chave (ciclo, PR, situação, id do próximo item), sem título.
Só lê; não grava nada. Sem dependência fora da biblioteca padrão.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys

PREFIXO = "Estado lido agora: "
SEM_PROXIMO = "nenhum item livre"
_ESTADO = re.compile(r"^Estado lido agora: ciclo da tarefa (?P<tarefa>\S+) \(PR #(?P<pr>\w+)\) em '(?P<estado>[^']+)'; próximo item da fila: (?P<resto>.+?)\.?$")


def montar(ciclo: dict, proximo) -> str:
    """Texto do estado a partir do `ciclo` e do `fila.proximo` de `next_task.py`; "" se faltar o essencial (tarefa, PR ou situação)."""
    tarefa, pr, situacao = ciclo.get("tarefa"), ciclo.get("pr"), ciclo.get("estado")
    if any(v is None or not str(v).strip() for v in (tarefa, pr, situacao)):
        return ""
    if proximo and proximo.get("id"):
        resto = "%s — %s" % (proximo["id"], str(proximo.get("titulo") or "").strip() or "sem título")
    else:
        resto = SEM_PROXIMO
    return "%sciclo da tarefa %s (PR #%s) em '%s'; próximo item da fila: %s." % (PREFIXO, tarefa, pr, situacao, resto)


def estado_da_fila(raiz, timeout: int = 10) -> str:
    """Estado real do projeto em `raiz` (via `scripts/next_task.py`); "" em qualquer falha."""
    try:
        r = subprocess.run([sys.executable, "scripts/next_task.py"], cwd=str(raiz), capture_output=True, text=True, timeout=timeout)
        d = json.loads(r.stdout)
        return montar(d.get("ciclo") or {}, (d.get("fila") or {}).get("proximo"))
    except Exception:
        return ""


def ler(texto):
    """Chave `{tarefa, pr, estado, proximo}` do estado, ou None se o texto não está no formato de `montar`. `proximo` é o id, ou None quando não há item livre."""
    m = _ESTADO.match(texto.strip()) if isinstance(texto, str) else None
    if not m:
        return None
    resto = m.group("resto")
    proximo = None if resto.startswith(SEM_PROXIMO) else resto.split(" — ", 1)[0].strip()
    return {"tarefa": m.group("tarefa"), "pr": m.group("pr"), "estado": m.group("estado"), "proximo": proximo}


def mesmo_estado(a, b) -> bool:
    """True só se os dois textos têm a mesma chave; texto fora do formato nunca é igual a nada (na dúvida, pergunta)."""
    ka, kb = ler(a), ler(b)
    return ka is not None and ka == kb
