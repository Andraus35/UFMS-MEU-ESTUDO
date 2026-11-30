#!/usr/bin/env python3
"""email_gate: nenhum e-mail PESSOAL em arquivo versionado de repositório público, fora de uma lista FECHADA de exceções (PP-14, E74; decisão dele de 29/11/2026).

Pessoal = endereço de provedor de consumo (gmail.com, hotmail.com, outlook.com...). Institucionais (ufms.br, fapec.org), de sistema (notifications@github.com, noreply@...)
e de exemplo (example.com) não contam. Endereço mascarado (`a***@gmail.com`) não casa com o padrão e é sempre permitido.

Exceção = texto FUNCIONAL colado na Zapia ou usado por código que o gera (mascarar exigiria nova colagem). `config/emails_excecoes.json` lista cada arquivo com o MÁXIMO de
ocorrências: um endereço novo ou a mais num arquivo de exceção reprova; exceção sem ocorrência (obsoleta) também reprova, para a lista só encolher.

Uso: python scripts/email_gate.py --check [--root DIR] [--json]. Saída 0 = ok, 2 = violação. A saída mostra o endereço mascarado, nunca inteiro.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "config/emails_excecoes.json"
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})")
CONSUMO = {"gmail.com", "googlemail.com", "hotmail.com", "outlook.com", "live.com", "msn.com", "yahoo.com", "yahoo.com.br", "icloud.com", "me.com", "proton.me",
           "protonmail.com", "bol.com.br", "uol.com.br", "terra.com.br", "ig.com.br", "globo.com", "zoho.com", "aol.com", "gmx.com"}


def arquivos(root):
    r = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, text=True)
    if r.returncode == 0 and r.stdout:
        return [p for p in r.stdout.split("\0") if p]
    return [str(p.relative_to(root)) for p in Path(root).rglob("*") if p.is_file() and ".git" not in p.parts]


def mascarar(email):
    return email[0] + "***" + email[email.index("@"):]


def ocorrencias(root):
    """{arquivo: Counter(endereço mascarado -> n)} só com endereços de provedor de consumo."""
    out = {}
    for rel in arquivos(root):
        try:
            texto = (Path(root) / rel).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        c = Counter(mascarar(m.group(0)) for m in EMAIL_RE.finditer(texto) if m.group(1).lower() in CONSUMO)
        if c:
            out[rel] = c
    return out


def verificar(root):
    root = Path(root)
    try:
        cfg = json.loads((root / CONFIG).read_text(encoding="utf-8"))
        exc = cfg["excecoes"]
    except (OSError, ValueError, KeyError) as e:
        return [f"{CONFIG} ausente ou inválido ({type(e).__name__})"], {}
    achados = ocorrencias(root)
    falhas = []
    for rel, c in sorted(achados.items()):
        n = sum(c.values())
        if rel not in exc:
            falhas.append(f"{rel}: {n} e-mail(s) pessoal(is) ({', '.join(sorted(c))}) fora da lista de exceções: mascare (primeira letra + ***@domínio)")
        elif n > int(exc[rel]["max"]):
            falhas.append(f"{rel}: {n} ocorrência(s), a exceção permite no máximo {exc[rel]['max']}")
    for rel, e in sorted(exc.items()):
        if not str(e.get("motivo", "")).strip():
            falhas.append(f"{rel}: exceção sem motivo")
        if rel not in achados:
            falhas.append(f"{rel}: exceção obsoleta (sem e-mail pessoal no arquivo): remova de {CONFIG}")
    return falhas, achados


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", required=True)
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    falhas, achados = verificar(a.root)
    if a.json:
        print(json.dumps({"resultado": "REPROVADO" if falhas else "PASS", "falhas": falhas, "arquivos_com_email_pessoal": len(achados)}, ensure_ascii=False, indent=1))
    else:
        for f in falhas:
            print("FALHA " + f)
        print("E-MAIL GATE REPROVADO" if falhas else f"OK: e-mails pessoais só nas {len(achados)} exceções funcionais")
    return 2 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
