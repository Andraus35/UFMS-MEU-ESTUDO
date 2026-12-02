"""Formato canônico de `state/WORKFLOW.json` (AUD-01, 01/12/2026): só a FORMATAÇÃO, nunca o conteúdo.

Cada item de `work_queue` fica em UMA linha; o restante segue com `indent=2`. O conteúdo JSON é idêntico ao do formato antigo (`json.loads` dá o mesmo objeto), mas o arquivo ocupa cerca de
9 KB a menos, que é a folga do START (limite do E92 inalterado). Todo escritor do WORKFLOW deve usar `dumps`, senão o arquivo volta ao tamanho antigo."""
from __future__ import annotations

import json


def dumps(wf: dict) -> str:
    partes = []
    for chave, valor in wf.items():
        if chave == "work_queue" and isinstance(valor, list) and valor:
            corpo = "[\n" + ",\n".join("    " + json.dumps(i, ensure_ascii=False) for i in valor) + "\n  ]"
        else:
            corpo = json.dumps(valor, ensure_ascii=False, indent=2).replace("\n", "\n  ")
        partes.append(f"  {json.dumps(chave, ensure_ascii=False)}: {corpo}")
    return "{\n" + ",\n".join(partes) + "\n}\n"
