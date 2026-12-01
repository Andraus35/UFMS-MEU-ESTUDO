#!/usr/bin/env python3
"""Registra o recibo de um merge e a nova tarefa ativa nos quatro documentos de estado, de uma vez.

Atualiza `state/WORKFLOW.json`, `ROADMAP.md`, `memory/HANDOFF.md` e o STATUS reconciliado, para que o
`governance_sync_gate` não encontre divergência. Sem --apply, só mostra o que mudaria.

Uso: python scripts/record_merge_receipt.py --merged-pr 69 --merged-sha <40 hex> \
        --new-task RM-08 --new-scope <scope> --new-branch <branch> --new-pr 70 [--apply]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    import workflow_format
except ModuleNotFoundError:  # uso como pacote
    from scripts import workflow_format

ROOT = Path(__file__).resolve().parents[1]
DOCS = ("ROADMAP.md", "memory/HANDOFF.md", "docs/governanca/STATUS_BRANCHES_RECONCILIADO_20261105.md")
BLOCK_RE = re.compile(r"(<!-- GOVERNANCE-CHECKPOINT:START -->)(.*?)(<!-- GOVERNANCE-CHECKPOINT:END -->)", re.S)
MERGE_RE = re.compile(r"Último merge comprovado: PR #\d+; SHA [0-9a-f]{40}")
# Linhas de capacidade do checkpoint: texto fixo e verdadeiro, gerado aqui (não copiado de um checkpoint antigo).
PERSIST_RE = re.compile(r"^- Persistência pessoal desabilitada;.*$", re.M)
EXEC_RE = re.compile(r"^- (?:Alterações por API GitHub; hooks locais.*|Gates e hooks locais:.*)$", re.M)
PERSIST_LINE = ("- Persistência pessoal desabilitada; sem dados pessoais nem credenciais no repositório. Zapia, Notebook, hook de "
                "Gmail e `entrada` não são declarados implantados por este checkpoint: só constam como autorrelato conferido por código, "
                "e o que não foi conferido fica registrado como não verificado no HANDOFF.")
EXEC_LINE = ("- Gates e hooks locais: o resultado vale só para a sessão que os executou e fica registrado no commit e na CI; "
             "este checkpoint não afirma execução nem a dispensa. A CI não substitui hooks locais.")
FALSAS = ("hooks locais não executados", "sem dados pessoais, credenciais, replay real ou integrações externas")
ACTIVE_RE = re.compile(r"Frente ativa: \*\*[^*\n]+\*\*; branch `[^`\n]*`; base main; fase \w+\.")


def plan(root: Path, a) -> dict:
    wf_path = root / "state/WORKFLOW.json"
    wf = json.loads(wf_path.read_text(encoding="utf-8"))
    if not re.fullmatch(r"[0-9a-f]{40}", a.merged_sha):
        raise ValueError("--merged-sha precisa ter 40 caracteres hexadecimais")
    if wf["active"].get("pr_number") != a.merged_pr:
        raise ValueError(f"o PR ativo no WORKFLOW é #{wf['active'].get('pr_number')}, não #{a.merged_pr}")
    merged_task = wf["active"]["task_id"]
    wf["last_merged"] = {"task_id": merged_task, "pr_number": a.merged_pr, "merge_commit_sha": a.merged_sha}
    wf["active"] = {"task_id": a.new_task, "scope": a.new_scope, "branch": a.new_branch,
                    "pr_number": a.new_pr, "base": "main", "phase": "review"}
    wf["notes"] = (f"PR #{a.merged_pr} integrado em main no merge commit {a.merged_sha}. Frente única ativa: {a.new_task} "
                   f"({a.new_scope}), branch {a.new_branch}, PR #{a.new_pr}. CURRENT E0, zero eventos/resultados; "
                   "PROGRESS intocado. Repositório público; persistência pessoal desabilitada e sem credenciais no repositório.")
    out = {"state/WORKFLOW.json": workflow_format.dumps(wf)}
    merge_line = f"Último merge comprovado: PR #{a.merged_pr}; SHA {a.merged_sha}"
    active_line = f"Frente ativa: **{a.new_task} / PR #{a.new_pr}**; branch `{a.new_branch}`; base main; fase review."
    for rel in DOCS:
        text = (root / rel).read_text(encoding="utf-8")
        blocks = BLOCK_RE.findall(text)
        if len(blocks) != 1:
            raise ValueError(f"{rel}: bloco GOVERNANCE-CHECKPOINT ausente ou duplicado")
        inner = blocks[0][1]
        if (len(MERGE_RE.findall(inner)) != 1 or len(ACTIVE_RE.findall(inner)) != 1
                or len(PERSIST_RE.findall(inner)) != 1 or len(EXEC_RE.findall(inner)) != 1):
            raise ValueError(f"{rel}: linhas do checkpoint ausentes ou duplicadas")
        inner = ACTIVE_RE.sub(lambda _: active_line, MERGE_RE.sub(lambda _: merge_line, inner))
        inner = EXEC_RE.sub(lambda _: EXEC_LINE, PERSIST_RE.sub(lambda _: PERSIST_LINE, inner))
        text = BLOCK_RE.sub(lambda m: m.group(1) + inner + m.group(3), text, count=1)
        out[rel] = text
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--merged-pr", type=int, required=True)
    ap.add_argument("--merged-sha", required=True)
    ap.add_argument("--new-task", required=True)
    ap.add_argument("--new-scope", required=True)
    ap.add_argument("--new-branch", required=True)
    ap.add_argument("--new-pr", type=int, required=True)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    root = Path(a.root)
    try:
        changes = plan(root, a)
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        print("FALHA: " + str(exc), file=sys.stderr)
        return 1
    for rel, text in changes.items():
        if a.apply:
            (root / rel).write_text(text, encoding="utf-8")
        print(("gravado: " if a.apply else "mudaria: ") + rel)
    if a.apply:
        print("Em seguida: python scripts/governance_sync_gate.py e python scripts/single_flow_gate.py --check")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
