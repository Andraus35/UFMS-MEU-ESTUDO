#!/usr/bin/env python3
"""Gate de ORDEM ENTRE BLOCOS (02/12/2026, pedido do proprietário; E118). Somente leitura, sem rede.

Lacuna que cobre: `state/BLOCOS.json` já tem `depende_de_blocos`, `gate` e `validacao`, e `next_task.blocos_status` já calcula "validado = arquivo de validação existe", mas
NADA impedia ativar um bloco cuja dependência não está validada. Regra do proprietário: nenhum bloco começa sem o anterior testado e validado.

Reusa a convenção existente (AGENTS.md: bloco é lote; validações E87 e E88 citam CADA gate do bloco). Regras:
 R1 bloco VALIDADO = o arquivo de `validacao` existe E cita cada gate do bloco (`G<n>.<m>` no começo da linha do gate);
 R2 bloco validado exige as dependências (`depende_de_blocos`) também validadas (nada fora de ordem);
 R3 bloco ATIVO (o `scope` de `state/WORKFLOW.json` cita `Lote B<n>`) exige todas as dependências validadas;
 R4 o `scope` ativo não pode citar um código de bloco (`Lote B<n>`) que não existe no plano.

LIMITES (honestos): prova ordem, presença e citação dos gates; NÃO prova que a CI do merge foi verde (`single_flow_gate.py --remote`), nem que a validação é boa, nem que o gate
rodou na execução real. Um arquivo de validação que cita os gates sem tê-los executado passa aqui; só a revisão e a CI remota pegam isso.

Uso: python scripts/bloco_ordem_gate.py --check [--root RAIZ]   (0 = OK; 1 = falha)"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_GATE_ID = re.compile(r"^(G\d+[A-Z]?\.\d+)\b")
_LOTE = re.compile(r"\bLote (B\d+[A-Z]?)\b")


def codigo(bloco_id: str) -> str:
    return bloco_id.split("-", 1)[0]


def validado(b: dict, root: Path) -> bool:
    """R1: arquivo existe e cita cada gate (só os gates com id `G...`)."""
    arq = root / str(b.get("validacao") or "-")
    if not arq.is_file():
        return False
    texto = arq.read_text(encoding="utf-8")
    ids = [m.group(1) for g in b.get("gate", []) if isinstance(g, str) and (m := _GATE_ID.match(g))]
    return all(i in texto for i in ids)


def verificar(blocos: dict, workflow: dict, root: Path = ROOT) -> list:
    erros, root = [], Path(root)
    lista = [b for b in blocos.get("blocos", []) if isinstance(b, dict) and b.get("id")]
    por_id = {b["id"]: b for b in lista}
    ok = {i: validado(b, root) for i, b in por_id.items()}
    for b in lista:
        deps = (b.get("classificacao") or {}).get("depende_de_blocos") or []
        for d in deps:
            if d not in por_id:
                erros.append(f"{b['id']}: depende de {d}, que não existe")
        if ok[b["id"]]:  # R2
            for d in deps:
                if d in por_id and not ok[d]:
                    erros.append(f"{b['id']}: validado fora de ordem, sem {d} validado")
    scope = str(((workflow or {}).get("active") or {}).get("scope") or "")
    por_codigo = {codigo(i): i for i in por_id}
    for cod in sorted(set(_LOTE.findall(scope))):
        if cod not in por_codigo:
            erros.append(f"o scope ativo cita {cod}, que não é um bloco do plano")  # R4
            continue
        b = por_id[por_codigo[cod]]
        for d in (b.get("classificacao") or {}).get("depende_de_blocos") or []:  # R3
            if d in por_id and not ok[d]:
                erros.append(f"{b['id']} está ativo no scope sem o bloco {d} validado")
    return erros


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Gate de ordem entre blocos (somente leitura).")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--root", default=str(ROOT))
    a = ap.parse_args(argv)
    if not a.check:
        ap.print_help()
        return 2
    root = Path(a.root)
    try:
        blocos = json.loads((root / "state/BLOCOS.json").read_text(encoding="utf-8"))
        workflow = json.loads((root / "state/WORKFLOW.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print("FALHA: " + str(exc), file=sys.stderr)
        return 1
    erros = verificar(blocos, workflow, root)
    if erros:
        print("FALHA: " + "; ".join(erros), file=sys.stderr)
        return 1
    print("OK: ordem entre blocos respeitada (" + str(len(blocos.get("blocos", []))) + " blocos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
