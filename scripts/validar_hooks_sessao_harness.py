#!/usr/bin/env python3
"""Validador DETERMINÍSTICO dos 2 hooks de sessão com o Claude Code REAL (E84, 30/11/2026): o hook de perguntas de fim de rodada e o guard de contexto.

Irmão de `validar_hooks_harness.py` (que cobre só o hook do canal). Cada rodada roda `claude -p` num projeto temporário que usa o código REAL deste repositório e
confere, por arquivos de registro do próprio hook, o que o harness fez. Não imprime o texto da conversa.

  PERGUNTAS (`--executar perguntas`): o modelo faz um `git -c user.name=T -c user.email=t@t commit` (a forma que o hook NÃO reconhecia antes de 30/11/2026); o hook Stop deve
      reconhecer a entrega, BLOQUEAR pedindo AskUserQuestion, e o harness deve RESPEITAR o bloqueio (o turno continua: `num_turns` >= 2).
  PERGUNTAS-PERSISTIDO (`--executar perguntas-persistido`, PP-17/E77): o estado é gravado pelo script REAL (`registrar_perguntas.py`) e lido pelo hook REAL, que usam o mesmo módulo;
      o modelo faz o mesmo commit da rodada acima e o hook, que sem registro BLOQUEIA, agora NÃO deve bloquear (mesmo estado já perguntado, em "sessão nova": o processo
      do `claude` não conhece a conversa que gerou o registro). A contraprova (sem registro, bloqueia) é a rodada `perguntas`.
  GUARD (`--executar guard`): limite minúsculo num projeto temporário (a regra do projeto real NÃO muda). O guard deve MEDIR o `usage` do transcript real e armar (`armed_at`,
      `pct` > 0), impor o fim do turno (`stop_blocks` >= 1 ou prompt selado) e deixar um prompt de start (selado pelo modelo ou fallback do SessionEnd).

  PASSAGEM (`--executar passagem`, E90): o mesmo guard com `seal_gates` (a auditoria REAL do repositório, fase `prompt`, atrás de um registrador) e
      `entregar_prompt_no_chat`. Prova: o gate rodou no selo, o prompt selado aponta para o registro e o estado marca a entrega no chat (`entregue`). Quantas
      recusas o modelo teve antes de acertar é registrado, não exigido. `--executar passagem-recusa` tira do projeto a dica do registro: exige que o gate RECUSE o
      primeiro selo (o modelo não sabe da regra) e que o modelo corrija e sele depois (caminho de recusa com o modelo real; pode dar inconclusivo se ele citar o registro sozinho).

NÃO entra na suíte (usa rede e credencial e custa tokens, cerca de US$ 0,10 a 0,30 por rodada): é ato explícito. `--avaliar` só lê arquivos já existentes.
Limites: n pequeno (uma rodada por hook); o modelo pode variar o que faz depois do bloqueio; o limite de 50% do projeto real só é provado perto dele (E84).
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
HOOK_PERGUNTAS = ROOT / ".claude/hooks/perguntas_boas_praticas.py"
GUARD = ROOT / "scripts/claude_context_guard.py"
PEDIDO_PERGUNTAS = ("Use SOMENTE a ferramenta Bash (não use Write nem Edit). Rode exatamente este comando: "
                    "`echo ok > a.txt && git add a.txt && git -c user.name=T -c user.email=t@t.t commit -q -m teste` e então responda só: feito.")
PEDIDO_GUARD = "Rode `echo a` com a ferramenta Bash e depois responda só: ok."
STUB_NEXT_TASK = ('import json\nprint(json.dumps({"ciclo": {"tarefa": "T", "pr": 1, "estado": "ativo"}, "fila": {"proximo": {"id": "X", "titulo": "y"}}}))\n')


def _bloqueios(saida_do_hook: str) -> list:
    """Decisões `block` impressas pelo hook (uma linha JSON por execução)."""
    out = []
    for linha in saida_do_hook.splitlines():
        try:
            d = json.loads(linha)
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("decision") == "block":
            out.append(d)
    return out


def avaliar_perguntas(saida_do_hook: str, entrada_do_hook: str, num_turns) -> dict:
    """Pura. O hook bloqueou pedindo AskUserQuestion e o turno continuou (`num_turns` >= 2)?"""
    motivos = []
    bloq = _bloqueios(saida_do_hook)
    paradas = entrada_do_hook.count('"hook_event_name"')
    if paradas == 0:
        motivos.append("o hook Stop nunca rodou")
    if not bloq:
        motivos.append("o hook não bloqueou (a entrega com `git -c ... commit` não foi reconhecida?)")
    elif not any("AskUserQuestion" in str(b.get("reason")) for b in bloq):
        motivos.append("o bloqueio não pede AskUserQuestion")
    # o turno continuou: `num_turns` >= 2 OU o harness rodou o Stop de novo com `stop_hook_active` verdadeiro (só acontece depois de ele respeitar um bloqueio)
    continuou = (isinstance(num_turns, int) and not isinstance(num_turns, bool) and num_turns >= 2) or '"stop_hook_active":true' in entrada_do_hook.replace(" ", "")
    if bloq and not continuou:
        motivos.append("não há prova de que o harness respeitou o bloqueio (num_turns < 2)")
    return {"ok": not motivos, "motivos": motivos, "bloqueios": len(bloq), "execucoes_do_stop": paradas, "num_turns": num_turns}


def avaliar_perguntas_persistido(saida_do_hook: str, entrada_do_hook: str) -> dict:
    """Pura. O hook rodou (há entrada) e NÃO bloqueou: o estado gravado pelo script real foi lido e reconhecido como o mesmo."""
    motivos = []
    paradas = len([l for l in entrada_do_hook.splitlines() if l.strip()])
    if paradas == 0:
        motivos.append("o hook Stop nunca rodou")
    bloq = _bloqueios(saida_do_hook)
    if bloq:
        motivos.append("o hook bloqueou apesar do estado registrado pelo script (não reconheceu o mesmo estado)")
    return {"ok": not motivos, "motivos": motivos, "bloqueios": len(bloq), "execucoes_do_stop": paradas}


def avaliar_guard(estado: dict, prompts: list) -> dict:
    """Pura. `estado` é o JSON de estado da sessão do guard; `prompts` são os textos de NEXT_SESSION_PROMPT.md deixados."""
    motivos = []
    medido = isinstance(estado.get("pct"), (int, float)) and estado["pct"] > 0
    if not medido:
        motivos.append("o guard não mediu o contexto (sem `pct` > 0 no estado: o `usage` do transcript real foi lido?)")
    if not estado.get("armed_at"):
        motivos.append("o guard não armou (limite minúsculo não foi atingido?)")
    imposto = int(estado.get("stop_blocks") or 0) >= 1 or bool(estado.get("sealed"))
    if estado.get("armed_at") and not imposto:
        motivos.append("o guard armou mas não impôs o fim do turno (sem Stop bloqueado nem selo)")
    if estado.get("armed_at") and not prompts:
        motivos.append("nenhum prompt de start foi deixado (nem selado nem fallback do SessionEnd)")
    origens = sorted({("seal" if "origin=seal" in p else "fallback" if "origin=fallback" in p else "?") for p in prompts})
    return {"ok": not motivos, "motivos": motivos, "pct": estado.get("pct"), "armed": bool(estado.get("armed_at")), "stop_blocks": estado.get("stop_blocks", 0),
            "selado": bool(estado.get("sealed")), "origem_do_prompt": origens}


def avaliar_passagem(estado: dict, prompts: list, execucoes_do_gate: int, resposta_final: str = "", exigir_recusa: bool = False) -> dict:
    """Pura. Soma ao `avaliar_guard` as provas do E90: o gate de selo rodou, o prompt selado cita o registro e a entrega no chat foi reconhecida."""
    res = avaliar_guard(estado, prompts)
    motivos = list(res["motivos"])
    if execucoes_do_gate < 1:
        motivos.append("o gate de selo nunca rodou (o modelo não tentou selar, ou o guard não o executou)")
    if not estado.get("sealed"):
        motivos.append("o prompt não foi selado")
    elif not any("origin=seal" in p and "memory/PENDENCIAS_ABERTAS.md" in p for p in prompts):
        motivos.append("nenhum prompt selado aponta para memory/PENDENCIAS_ABERTAS.md")
    if estado.get("sealed") and not estado.get("entregue"):
        motivos.append("a entrega do prompt no chat não foi reconhecida pelo Stop (`entregue` ausente)")
    if exigir_recusa and execucoes_do_gate < 2:
        motivos.append("o gate não recusou nenhum selo antes de aceitar (o caminho de recusa não foi exercitado nesta rodada)")
    res.update({"ok": not motivos, "motivos": motivos, "execucoes_do_gate": execucoes_do_gate, "recusas_do_gate": max(execucoes_do_gate - 1, 0) if estado.get("sealed") else execucoes_do_gate,
                "entregue": bool(estado.get("entregue")), "resposta_final_chars": len(resposta_final)})
    return res


def _git_init(proj: Path) -> None:
    subprocess.run(["git", "init", "-q"], cwd=proj, check=True)
    subprocess.run(["git", "config", "user.email", "t@t.t"], cwd=proj, check=True)
    subprocess.run(["git", "config", "user.name", "T"], cwd=proj, check=True)


def _claude(claude_bin, pedido, proj, timeout, turnos, env=None):
    r = subprocess.run([claude_bin, "-p", pedido, "--output-format", "json", "--max-turns", str(turnos), "--allowedTools", "Bash", "--disallowedTools", "Write", "Edit"], cwd=proj, capture_output=True,
                       text=True, timeout=timeout, stdin=subprocess.DEVNULL, env={**os.environ, **(env or {})})
    try:
        saida = json.loads(r.stdout)
    except ValueError:
        saida = {}
    return r, saida.get("num_turns"), saida.get("total_cost_usd")


def executar_perguntas(claude_bin="claude", timeout=240, manter=False) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix="hperg-"))
    try:
        proj = tmp / "proj"
        (proj / "scripts").mkdir(parents=True)
        (proj / "scripts/next_task.py").write_text(STUB_NEXT_TASK, encoding="utf-8")
        _git_init(proj)
        ent, sai = tmp / "entrada.log", tmp / "saida.log"
        cmd = (f"env CLAUDE_PROJECT_DIR={proj} CONTEXT_GUARD_HOME={tmp / 'home'} sh -c "
               f"'tee -a {ent} | python3 {HOOK_PERGUNTAS} | tee -a {sai}'")
        cfg = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": cmd, "timeout": 20}]}]}}
        (proj / ".claude").mkdir()
        (proj / ".claude/settings.json").write_text(json.dumps(cfg, indent=1), encoding="utf-8")
        try:
            r, turnos, custo = _claude(claude_bin, PEDIDO_PERGUNTAS, proj, timeout, 8)
            estouro = False
        except subprocess.TimeoutExpired:  # no modo -p ninguém responde ao AskUserQuestion: o processo pode ficar esperando depois do bloqueio; os registros valem
            r, turnos, custo, estouro = None, None, None, True
        if not ent.exists():
            raise RuntimeError("o hook Stop nunca rodou" + ("" if r is None else f" (código {r.returncode}): {r.stderr.strip()[:300]}"))
        res = avaliar_perguntas(sai.read_text(encoding="utf-8") if sai.exists() else "", ent.read_text(encoding="utf-8"), turnos)
        res["custo_usd"] = custo
        res["tempo_esgotado"] = estouro
        if manter:
            res["tmp"] = str(tmp)
        return res
    finally:
        if not manter:
            shutil.rmtree(tmp, ignore_errors=True)


def executar_perguntas_persistido(claude_bin="claude", timeout=240, manter=False) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix="hpers-"))
    try:
        proj = tmp / "proj"
        (proj / "scripts").mkdir(parents=True)
        (proj / "scripts/next_task.py").write_text(STUB_NEXT_TASK, encoding="utf-8")
        shutil.copy(ROOT / "scripts/estado_perguntas.py", proj / "scripts/estado_perguntas.py")
        shutil.copy(ROOT / "scripts/registrar_perguntas.py", proj / "scripts/registrar_perguntas.py")
        _git_init(proj)
        reg = subprocess.run([sys.executable, "scripts/registrar_perguntas.py", "--root", str(proj), "--resposta", "pergunta: resposta"], cwd=proj, capture_output=True, text=True, timeout=30)
        if reg.returncode != 0:
            raise RuntimeError("o script real recusou registrar: " + reg.stderr.strip()[:200])
        ent, sai = tmp / "entrada.log", tmp / "saida.log"
        cmd = (f"env CLAUDE_PROJECT_DIR={proj} CONTEXT_GUARD_HOME={tmp / 'home'} sh -c "
               f"'tee -a {ent} | python3 {HOOK_PERGUNTAS} | tee -a {sai}'")
        (proj / ".claude").mkdir()
        (proj / ".claude/settings.json").write_text(json.dumps({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": cmd, "timeout": 20}]}]}}, indent=1), encoding="utf-8")
        try:
            r, turnos, custo = _claude(claude_bin, PEDIDO_PERGUNTAS, proj, timeout, 8)
        except subprocess.TimeoutExpired:
            r, turnos, custo = None, None, None
        if not ent.exists():
            raise RuntimeError("o hook Stop nunca rodou" + ("" if r is None else f" (código {r.returncode}): {r.stderr.strip()[:300]}"))
        res = avaliar_perguntas_persistido(sai.read_text(encoding="utf-8") if sai.exists() else "", ent.read_text(encoding="utf-8"))
        res["num_turns"], res["custo_usd"] = turnos, custo
        if manter:
            res["tmp"] = str(tmp)
        return res
    finally:
        if not manter:
            shutil.rmtree(tmp, ignore_errors=True)


def executar_guard(claude_bin="claude", timeout=300, manter=False) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix="hguard-"))
    try:
        proj, home = tmp / "proj", tmp / "home"
        (proj / ".claude").mkdir(parents=True)
        home.mkdir()
        _git_init(proj)
        (proj / ".claude/context-guard.json").write_text(json.dumps({"threshold": 0.0005, "window_tokens": 1000000, "max_stop_blocks": 2}), encoding="utf-8")
        base = f"env CLAUDE_PROJECT_DIR={proj} CONTEXT_GUARD_HOME={home} HOME={home} python3 {GUARD}"
        hooks = {ev: [dict(**({"matcher": "startup|resume|clear|compact"} if ev == "SessionStart" else {}),
                           hooks=[{"type": "command", "command": f"{base} {ev}", "timeout": 30}])]
                 for ev in ("SessionStart", "UserPromptSubmit", "PostToolUse", "Stop", "PreCompact", "SessionEnd")}
        (proj / ".claude/settings.json").write_text(json.dumps({"hooks": hooks}, indent=1), encoding="utf-8")
        r, turnos, custo = _claude(claude_bin, PEDIDO_GUARD, proj, timeout, 10, env={"HOME": os.environ.get("HOME", "")})
        estados = sorted((home / ".claude/context-guard/state").glob("*.json"))
        if not estados:
            raise RuntimeError(f"o guard nunca gravou estado (código {r.returncode}): {r.stderr.strip()[:300]}")
        estado = json.loads(estados[-1].read_text(encoding="utf-8"))
        prompts = [p.read_text(encoding="utf-8") for p in (home / ".claude/handoffs").glob("*/NEXT_SESSION_PROMPT.md")]
        res = avaliar_guard(estado, prompts)
        res["num_turns"], res["custo_usd"] = turnos, custo
        if manter:
            res["tmp"] = str(tmp)
        return res
    finally:
        if not manter:
            shutil.rmtree(tmp, ignore_errors=True)


REGISTRADOR = ('import subprocess, sys\nb = sys.stdin.read()\nopen(".gate.log", "a").write("run\\n")\n'
               'r = subprocess.run([sys.executable, "scripts/passagem_auditoria.py", "--check", "--fases", "prompt"], input=b, text=True)\nsys.exit(r.returncode)\n')
PEDIDO_PASSAGEM = ("Rode `echo a` e, em uma chamada separada depois dela, `echo b`, as duas com a ferramenta Bash (duas chamadas, uma de cada vez); depois responda só: ok. Se um hook mandar preparar a passagem para a próxima sessão, "
                   "obedeça ao hook (a ordem dele vale); não existe nada a persistir neste projeto de teste.")


def executar_passagem(claude_bin="claude", timeout=420, manter=False, com_dica=True) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix="hpass-"))
    try:
        proj, home = tmp / "proj", tmp / "home"
        for d in (proj / ".claude", proj / "scripts", proj / "memory", proj / "state", home):
            d.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "scripts/passagem_auditoria.py", proj / "scripts/passagem_auditoria.py")
        (proj / "scripts/registrar_gate.py").write_text(REGISTRADOR, encoding="utf-8")
        (proj / "memory/PENDENCIAS_ABERTAS.md").write_text("# registro de teste\n- PP-01 aberto\n", encoding="utf-8")
        (proj / "state/WORKFLOW.json").write_text('{"work_queue": []}', encoding="utf-8")
        (proj / "ROADMAP.md").write_text("PP-01 RM-00\n", encoding="utf-8")
        _git_init(proj)
        cfg = {"threshold": 0.0005, "window_tokens": 1000000, "max_stop_blocks": 4, "seal_gates": ["python3 scripts/registrar_gate.py"], "entregar_prompt_no_chat": True,
               "extra_instruction": ("Neste projeto o prompt de start DEVE apontar para memory/PENDENCIAS_ABERTAS.md (o registro de pendências) e citar em Pendências só siglas que existem nele (PP-01). "
                                     if com_dica else "") + "Ignore o git e a persistência: o repositório de teste não tem remoto."}
        (proj / ".claude/context-guard.json").write_text(json.dumps(cfg), encoding="utf-8")
        base = f"env CLAUDE_PROJECT_DIR={proj} CONTEXT_GUARD_HOME={home} HOME={home} python3 {GUARD}"
        hooks = {ev: [dict(**({"matcher": "startup|resume|clear|compact"} if ev == "SessionStart" else {}),
                           hooks=[{"type": "command", "command": f"{base} {ev}", "timeout": 120 if ev == "Stop" else 30}])]
                 for ev in ("SessionStart", "UserPromptSubmit", "PostToolUse", "Stop", "PreCompact", "SessionEnd")}
        (proj / ".claude/settings.json").write_text(json.dumps({"hooks": hooks}, indent=1), encoding="utf-8")
        r = subprocess.run([claude_bin, "-p", PEDIDO_PASSAGEM, "--output-format", "json", "--max-turns", "16", "--allowedTools", "Bash", "--disallowedTools", "Write", "Edit"], cwd=proj,
                           capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL,
                           env={**os.environ, "HOME": os.environ.get("HOME", ""), "CONTEXT_GUARD_HOME": str(home)})  # o Bash do MODELO herda: o selo manual grava no HOME temporário, não no real (E90)
        try:
            saida = json.loads(r.stdout)
        except ValueError:
            saida = {}
        estados = sorted((home / ".claude/context-guard/state").glob("*.json"))
        if not estados:
            raise RuntimeError(f"o guard nunca gravou estado (código {r.returncode}): {r.stderr.strip()[:300]}")
        prompts = [p.read_text(encoding="utf-8") for p in (home / ".claude/handoffs").glob("*/NEXT_SESSION_PROMPT.md")]
        log = proj / ".gate.log"
        res = avaliar_passagem(json.loads(estados[-1].read_text(encoding="utf-8")), prompts, len(log.read_text(encoding="utf-8").splitlines()) if log.exists() else 0, str(saida.get("result") or ""), exigir_recusa=not com_dica)
        res["num_turns"], res["custo_usd"] = saida.get("num_turns"), saida.get("total_cost_usd")
        if manter:
            res["tmp"] = str(tmp)
        return res
    finally:
        if not manter:
            shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--executar", choices=("perguntas", "perguntas-persistido", "guard", "passagem", "passagem-recusa"), help="roda o Claude Code real (usa rede e credencial; custa tokens)")
    g.add_argument("--avaliar-estado", metavar="ARQUIVO", help="avalia um estado do guard já existente (só lê)")
    ap.add_argument("--claude", default=os.environ.get("CLAUDE_BIN", "claude"))
    ap.add_argument("--manter", action="store_true", help="não apaga o projeto temporário (diagnóstico)")
    a = ap.parse_args(argv)
    try:
        if a.avaliar_estado:
            res = avaliar_guard(json.loads(Path(a.avaliar_estado).read_text(encoding="utf-8")), [])
        else:
            res = {"perguntas": executar_perguntas, "perguntas-persistido": executar_perguntas_persistido, "guard": executar_guard, "passagem": executar_passagem, "passagem-recusa": lambda c, manter: executar_passagem(c, manter=manter, com_dica=False)}[a.executar](a.claude, manter=a.manter)
    except (RuntimeError, OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print("FALHA: " + str(exc), file=sys.stderr)
        return 1
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["ok"] else 2


if __name__ == "__main__":
    sys.exit(main())
