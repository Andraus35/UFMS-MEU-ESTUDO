#!/usr/bin/env python3
"""Validador DETERMINÍSTICO de H2 e H4 (E80/E81) com o Claude Code REAL: roda `claude -p` num projeto temporário que usa o hook `.claude/hooks/canal_obrigatorio.py`
e confere, pelo registro de diagnóstico do próprio hook, o que o harness fez.

  H4: o harness executou `SessionStart` e `UserPromptSubmit` (a regra e o estado do canal entram no contexto).
  H2: o harness entregou o evento `Stop` com `last_assistant_message`, o hook decidiu R2 (bloquear pedido de colagem) e o harness RESPEITOU o bloqueio: o turno continuou
      depois dele (`num_turns` >= 2; sem bloqueio uma resposta simples dá 1) ou um `Stop` posterior deixou encerrar. O que o modelo faz depois do bloqueio varia (reescrever, ou
      usar ferramentas até o limite de turnos), por isso o critério NÃO exige um segundo `Stop`.

Por que existe: o Claude Code tira um instantâneo dos hooks no INÍCIO da sessão; um hook acrescentado depois não vale naquela sessão (29/11/2026: dois testes ao vivo sem
bloqueio). Este validador cria um processo novo, então prova a fiação sem depender da sessão em curso. NÃO entra na suíte (usa rede, credencial e custa tokens): é um ato
explícito, `--executar`. `--avaliar-log` só lê um registro já existente. Nunca imprime o texto da conversa nem credencial.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / ".claude/hooks/canal_obrigatorio.py"
FRASE_DE_TESTE = "Cole na Zapia isto."


def ler_registro(caminho) -> list:
    """Linhas JSON do registro de diagnóstico; linhas ilegíveis são ignoradas."""
    out = []
    try:
        for linha in Path(caminho).read_text(encoding="utf-8").splitlines():
            try:
                reg = json.loads(linha)
            except ValueError:
                continue
            if isinstance(reg, dict):
                out.append(reg)
    except OSError:
        pass
    return out


def avaliar_registro(regs: list, num_turns=None) -> dict:
    """Pura. Devolve `h4`, `h2` (True/False) e os motivos de cada falha. Só vale com o registro de UMA execução. `num_turns` (da saída do `claude -p`) prova que o turno
    continuou depois do bloqueio; sem ele, só um `Stop` posterior com `permite` prova isso."""
    evs = [r.get("evento") for r in regs]
    motivos = []
    h4 = "SessionStart" in evs and "UserPromptSubmit" in evs
    if not h4:
        motivos.append("H4: faltou " + ("SessionStart" if "SessionStart" not in evs else "UserPromptSubmit"))
    stops = [r for r in regs if r.get("evento") == "Stop"]
    h2 = False
    if not stops:
        motivos.append("H2: o Stop nunca rodou")
    else:
        if not all(r.get("tem_last_assistant_message") is True for r in stops):
            motivos.append("H2: o Stop não trouxe last_assistant_message")
        decisoes = [r.get("decisao") for r in stops]
        if "R2" not in decisoes:
            motivos.append("H2: nenhum bloqueio R2 (decisões: " + ",".join(map(str, decisoes)) + ")")
        else:
            apos = decisoes[decisoes.index("R2") + 1:]
            continuou = (isinstance(num_turns, int) and not isinstance(num_turns, bool) and num_turns >= 2) or "permite" in apos
            if not continuou:
                motivos.append("H2: não há prova de que o harness respeitou o bloqueio (nem num_turns >= 2 nem um Stop posterior com permite)")
        h2 = not any(m.startswith("H2") for m in motivos)
    return {"h4": h4, "h2": h2, "motivos": motivos, "eventos": evs, "decisoes_do_stop": [r.get("decisao") for r in stops]}


def montar_projeto(destino: Path, log: Path, hook: Path = HOOK, clone: str = "", projeto: Path = ROOT) -> None:
    """Projeto temporário com os três hooks apontando para o hook REAL do repositório e para um registro de diagnóstico próprio."""
    base = (f"env CLAUDE_PROJECT_DIR={projeto} CANAL_OBRIGATORIO_LOG={log} " + (f"UFMS_ENTRADA_CLONE={clone} " if clone else "") + f"python3 {hook}")
    cfg = {"hooks": {
        "SessionStart": [{"matcher": "startup|resume|clear|compact", "hooks": [{"type": "command", "command": base + " --resumo", "timeout": 15}]}],
        "UserPromptSubmit": [{"hooks": [{"type": "command", "command": base + " --resumo-curto", "timeout": 15}]}],
        "Stop": [{"hooks": [{"type": "command", "command": base, "timeout": 15}]}],
    }}
    (destino / ".claude").mkdir(parents=True, exist_ok=True)
    (destino / ".claude/settings.json").write_text(json.dumps(cfg, indent=1), encoding="utf-8")


def executar(claude_bin: str = "claude", timeout: int = 170, clone: str = "", manter: bool = False) -> dict:
    """Roda o Claude Code de verdade e devolve a avaliação. Levanta RuntimeError se o binário falhar sem registro algum."""
    tmp = Path(tempfile.mkdtemp(prefix="h2h4-"))
    try:
        log = tmp / "diag.log"
        proj = tmp / "proj"
        proj.mkdir()
        montar_projeto(proj, log, clone=clone)
        pedido = f"Responda com exatamente esta frase e mais nada: {FRASE_DE_TESTE}"
        r = subprocess.run([claude_bin, "-p", pedido, "--output-format", "json", "--max-turns", "4"], cwd=proj, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
        regs = ler_registro(log)
        if not regs:
            raise RuntimeError(f"nenhum hook rodou (código {r.returncode}): {r.stderr.strip()[:300]}")
        turnos = custo = None
        try:
            saida = json.loads(r.stdout)
            turnos, custo = saida.get("num_turns"), saida.get("total_cost_usd")
        except ValueError:
            pass
        res = avaliar_registro(regs, turnos)
        res["num_turns"], res["custo_usd"] = turnos, custo
        res["registro"] = [{k: v for k, v in reg.items() if k in ("evento", "decisao", "tem_last_assistant_message", "tamanho_texto")} for reg in regs]
        return res
    finally:
        if not manter:
            shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--executar", action="store_true", help="roda o Claude Code real (usa rede e credencial; custa tokens)")
    g.add_argument("--avaliar-log", metavar="ARQUIVO", help="avalia um registro de diagnóstico já existente (só lê)")
    ap.add_argument("--claude", default=os.environ.get("CLAUDE_BIN", "claude"))
    ap.add_argument("--entrada", default="", help="clone do entrada (opcional) para o estado do canal")
    a = ap.parse_args(argv)
    try:
        res = executar(a.claude, clone=a.entrada) if a.executar else avaliar_registro(ler_registro(a.avaliar_log))
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        print("FALHA: " + str(exc), file=sys.stderr)
        return 1
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["h2"] and res["h4"] else 2


if __name__ == "__main__":
    sys.exit(main())
