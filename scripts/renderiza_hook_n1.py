#!/usr/bin/env python3
"""Renderiza o texto do hook de Gmail (modelo versionado HOOK_NOTEBOOK, v7) a partir do `meta.json` de um kit N1, offline.

Não gera comandos, nonce nem hash novos: só lê `meta.json` (nome e `hash_corpo` de cada comando) e aplica o modelo do repositório.
Por isso NÃO substitui `prova_n1.sh preparar` (que cria nonce e hashes) e nunca deve ser seguido de um novo `preparar` depois de `colocar`.
Sem rede, sem token, sem escrita (a menos que --saida). Se existir `instrucao-hook-notebook.txt` ao lado do `meta.json`, informa se o texto é idêntico.

Uso: python scripts/renderiza_hook_n1.py --meta ~/n1/meta.json [--saida arquivo.txt]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import agendar_rotina  # noqa: E402
from zapia_n1_prep import FONTE_ARQUIVO  # noqa: E402

REPO_ENTRADA = "Andraus35/ufms-meu-estudo-entrada"
CREDENCIAL = "github_ufms_repo_token"


def renderizar(meta: dict, root: Path = ROOT) -> str:
    itens = meta.get("itens")
    if not isinstance(itens, dict) or not itens:
        raise ValueError("meta.json sem itens")
    pares = [(nome, dados["hash_corpo"]) for nome, dados in itens.items()]
    return agendar_rotina.renderizar_hook_notebook(repo=REPO_ENTRADA, credencial=CREDENCIAL, comandos=pares,
                                                   fonte_arquivo=FONTE_ARQUIVO, fonte_nome=meta.get("fonte_nome"), root=root)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--meta", required=True)
    ap.add_argument("--saida")
    a = ap.parse_args(argv)
    meta_path = Path(a.meta).expanduser()
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        texto = renderizar(meta)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        print("FALHA: " + str(exc), file=sys.stderr)
        return 1
    existente = meta_path.parent / "instrucao-hook-notebook.txt"
    if existente.is_file():
        igual = existente.read_text(encoding="utf-8") == texto
        print(f"instrucao-hook-notebook.txt ao lado do meta.json: {'IDÊNTICO' if igual else 'DIFERENTE (modelo do repositório mudou)'}", file=sys.stderr)
    print("sha256 do texto: " + hashlib.sha256(texto.encode("utf-8")).hexdigest() + f"; {len(texto)} caracteres", file=sys.stderr)
    if a.saida:
        Path(a.saida).expanduser().write_text(texto, encoding="utf-8")
    else:
        print(texto)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
