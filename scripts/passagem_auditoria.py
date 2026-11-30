#!/usr/bin/env python3
"""passagem_auditoria: auditoria POR CÓDIGO que o hook de contexto exige antes de selar o prompt da próxima sessão (E90).

Fases (nesta ordem; todas só leem, nada é gravado):
  docs         os gates documentais saem com código 0 (bootstrap de engenharia, fluxo único, sincronia de governança, coesão, roadmap) e o ponto de
               retomada do HANDOFF cita o PR ativo do `state/WORKFLOW.json`.
  persistencia `memory/PENDENCIAS_ABERTAS.md` existe, tem as quatro seções, foi atualizado NESTE ciclo (mudou na branch em relação à `main` ou leva a data de
               hoje), cada linha marcada RESOLVIDO/FEITO traz evidência (SHA, PR ou arquivo) e todo item aberto de `state/BLOCOS.json` consta no WORKFLOW ou aqui.
  saneamento   árvore limpa (nenhum arquivo alterado ou novo fora do git), branch com upstream e sem commits locais não enviados.
  prompt       o prompt de start (stdin ou --prompt-file) aponta para o registro e toda sigla de item que cita em `## Pendências` (PP-nn, RM-nn, Pnn, Enn…)
               existe no registro, no WORKFLOW ou no ROADMAP.

Uso: python scripts/passagem_auditoria.py --check [--fases docs,persistencia,saneamento,prompt] [--prompt-file F] [--root DIR] [--json]
Saída 0 = auditoria passou; 2 = reprovada (cada falha numa linha `FALHA <fase>: ...`).

Limites honestos: prova presença, consistência e estado do git; NÃO prova que o conteúdo do registro é verdadeiro nem completo (o modelo redige) e não vê o chat.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRO = "memory/PENDENCIAS_ABERTAS.md"
FASES = ("docs", "persistencia", "saneamento", "prompt")
GATES = (
    ("bootstrap", ["scripts/bootstrap.py", "--mode", "engineering"]),
    ("single_flow_gate", ["scripts/single_flow_gate.py", "--check"]),
    ("governance_sync_gate", ["scripts/governance_sync_gate.py"]),
    ("doc_cohesion", ["scripts/doc_cohesion.py", "--check"]),
    ("roadmap_gate", ["scripts/roadmap_gate.py", "--check"]),
)
SECOES = (r"^## 1\.", r"^## 2\.", r"^## 3\.", r"^## 4\.")
SIGLA_RE = re.compile(r"\b(?:PP-\d+[A-Z]?|RM-\d+|P\d{1,2}|E\d{2,3}[A-Z]?|S\d{1,2}|G\d(?:\.\d)?|C\d)\b")
EVIDENCIA_RE = re.compile(r"\b(?=[0-9a-f]*\d)[0-9a-f]{7,40}\b|#\d+|\b[\w./-]+\.(?:md|py|json|yml|csv)\b|\brun \d+")  # SHA (com dígito), PR #n, arquivo ou run n


def sh(args, cwd, timeout=300):
    try:
        r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.SubprocessError) as e:
        return 127, f"{type(e).__name__}: {e}"


def git(root, *args):
    c, o = sh(["git", "-C", str(root), *args], root, 30)
    return o if c == 0 else None


def rodar_gate(root, nome, args):
    """Executa um gate documental; devolve (ok, última linha de saída)."""
    c, o = sh([sys.executable, *args], root)
    return c == 0, (o.splitlines() or [""])[-1][:160]


def fase_docs(root, gate=rodar_gate):
    falhas = []
    for nome, args in GATES:
        ok, resumo = gate(root, nome, args)
        if not ok:
            falhas.append(f"gate {nome} reprovou: {resumo}")
    try:
        pr = json.loads((root / "state/WORKFLOW.json").read_text(encoding="utf-8"))["active"].get("pr_number")
        handoff = (root / "memory/HANDOFF.md").read_text(encoding="utf-8")
    except (OSError, ValueError, KeyError) as e:
        return falhas + [f"não foi possível ler WORKFLOW/HANDOFF ({type(e).__name__})"]
    i = handoff.find("PONTO DE RETOMADA")
    if i < 0:
        falhas.append("memory/HANDOFF.md sem o bloco `PONTO DE RETOMADA`")
    elif pr and f"#{pr}" not in handoff[i:i + 4000]:
        falhas.append(f"o ponto de retomada do HANDOFF não cita o PR ativo #{pr} do WORKFLOW")
    return falhas


def itens_abertos(root):
    """Ids de itens dos blocos que ainda não têm entrega (arquivo `deliverable` ausente)."""
    try:
        blocos = json.loads((root / "state/BLOCOS.json").read_text(encoding="utf-8"))["blocos"]
        fila = json.loads((root / "state/WORKFLOW.json").read_text(encoding="utf-8")).get("work_queue", [])
    except (OSError, ValueError, KeyError):
        return None
    entrega = {i["id"]: i.get("deliverable") for i in fila}
    ids = [i for b in blocos for i in b.get("itens", [])]
    return [i for i in ids if not (entrega.get(i) and (root / entrega[i]).is_file())]


def fase_persistencia(root, hoje=None):
    reg = root / REGISTRO
    if not reg.is_file():
        return [f"{REGISTRO} não existe"]
    texto = reg.read_text(encoding="utf-8")
    falhas = [f"{REGISTRO} sem a seção `## {n}.`" for n, s in enumerate(SECOES, 1) if not re.search(s, texto, re.M)]
    # atualizado neste ciclo: mudou em relação à main (branch de trabalho) OU a data de hoje consta no cabeçalho
    hoje = hoje or dt.date.today()
    data = f"{hoje.day:02d}/{hoje.month:02d}/{hoje.year}"
    cab = texto.splitlines()[0] if texto else ""
    base = next((b for b in ("origin/main", "main") if git(root, "rev-parse", "--verify", "-q", b)), None)
    mudou = bool(base and git(root, "diff", "--name-only", f"{base}...HEAD", "--", REGISTRO))
    sujo = bool(git(root, "status", "--porcelain", "--", REGISTRO))
    if not (mudou or sujo or data in cab):
        falhas.append(f"{REGISTRO} não foi atualizado neste ciclo (não mudou em relação à main e o cabeçalho não leva {data})")
    for n, l in enumerate(texto.splitlines(), 1):
        if re.search(r"\b(RESOLVIDO|FEITO)\b", l) and not EVIDENCIA_RE.search(l):
            falhas.append(f"{REGISTRO}:{n}: item marcado RESOLVIDO/FEITO sem evidência (SHA, PR ou arquivo)")
    abertos = itens_abertos(root)
    if abertos is None:
        falhas.append("não foi possível ler state/BLOCOS.json e state/WORKFLOW.json")
    else:
        wf = (root / "state/WORKFLOW.json").read_text(encoding="utf-8")
        for i in abertos:
            if f'"{i}"' not in wf and i not in texto:
                falhas.append(f"item aberto {i} de state/BLOCOS.json não consta no WORKFLOW nem em {REGISTRO}")
    return falhas


def fase_saneamento(root):
    st = git(root, "status", "--porcelain")
    if st is None:
        return ["o diretório não é um repositório git"]
    falhas = []
    sujo = [l for l in st.splitlines() if l]
    if sujo:
        falhas.append(f"árvore com {len(sujo)} alteração(ões) não commitada(s): " + ", ".join(l.split(None, 1)[-1] for l in sujo[:6]))
    if git(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}") is None:
        falhas.append("a branch não tem upstream: nada foi enviado (git push -u origin <branch>)")
    else:
        nao = [l for l in (git(root, "log", "--oneline", "@{u}..HEAD") or "").splitlines() if l]
        if nao:
            falhas.append(f"{len(nao)} commit(s) local(is) não enviado(s)")
    return falhas


def secao_pendencias(prompt):
    m = re.search(r"^## Pendências\s*$(.*?)(?=^## |\Z)", prompt, re.M | re.S)
    return m.group(1) if m else ""


def fase_prompt(root, prompt):
    if not prompt or not prompt.strip():
        return ["prompt de start ausente (passe-o por stdin ou --prompt-file)"]
    falhas = []
    if REGISTRO not in prompt:
        falhas.append(f"o prompt não aponta para {REGISTRO}")
    try:
        conhecido = "\n".join((root / p).read_text(encoding="utf-8") for p in (REGISTRO, "state/WORKFLOW.json", "ROADMAP.md"))
    except OSError:
        return falhas + ["não foi possível ler o registro, o WORKFLOW e o ROADMAP"]
    for s in sorted(set(SIGLA_RE.findall(secao_pendencias(prompt)))):
        if not re.search(rf"\b{re.escape(s)}\b", conhecido):
            falhas.append(f"o prompt cita {s} em Pendências, mas {s} não está no registro, no WORKFLOW nem no ROADMAP")
    return falhas


def auditar(root, fases=FASES, prompt=None, gate=rodar_gate, hoje=None):
    res = {}
    for f in fases:
        if f == "docs":
            res[f] = fase_docs(root, gate)
        elif f == "persistencia":
            res[f] = fase_persistencia(root, hoje)
        elif f == "saneamento":
            res[f] = fase_saneamento(root)
        elif f == "prompt":
            res[f] = fase_prompt(root, prompt)
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", required=True)
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--fases", default=",".join(FASES))
    ap.add_argument("--prompt-file")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    fases = [f for f in a.fases.split(",") if f]
    if any(f not in FASES for f in fases):
        print(f"fase inválida; use {', '.join(FASES)}", file=sys.stderr)
        return 2
    prompt = None
    if "prompt" in fases:
        prompt = Path(a.prompt_file).read_text(encoding="utf-8") if a.prompt_file else (sys.stdin.read() if not sys.stdin.isatty() else "")
    res = auditar(Path(a.root), fases, prompt)
    falhou = {f: v for f, v in res.items() if v}
    if a.json:
        print(json.dumps({"resultado": "REPROVADA" if falhou else "PASS", "fases": res}, ensure_ascii=False, indent=1))
    else:
        for f, v in falhou.items():
            for x in v:
                print(f"FALHA {f}: {x}")
        print("AUDITORIA REPROVADA: corrija e sele de novo." if falhou else f"AUDITORIA OK ({', '.join(fases)})")
    return 2 if falhou else 0


if __name__ == "__main__":
    sys.exit(main())
