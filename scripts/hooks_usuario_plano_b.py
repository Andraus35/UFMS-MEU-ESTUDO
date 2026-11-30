#!/usr/bin/env python3
"""Plano B dos hooks do projeto (E84, 30/11/2026): gera os hooks de USUÁRIO que carregam os hooks do repositório quando a sessão sobe com a
pasta de trabalho fora dele (acontece com dois repositórios anexados: a pasta vira o pai comum, ex. `/home/user`, e o `.claude/settings.json` do
projeto não carrega).

Os hooks são DERIVADOS do `.claude/settings.json` do projeto (sem duplicar texto) e só atuam fora do repositório: com a pasta dentro dele
(`$PWD` igual à raiz ou abaixo), saem em silêncio para não rodar duas vezes. Cada comando fixa `CLAUDE_PROJECT_DIR` na raiz do repositório.

Segurança: DRY-RUN por padrão (só mostra); `--apply` grava `~/.claude/settings.json`, com cópia `settings.json.bak-AAAAMMDDHHMMSS`, tocando SÓ a chave
`hooks` (permissões e o resto ficam como estão) e só as entradas deste plano (reconhecidas pelo marcador); JSON inválido: nada é escrito.
Uso:  python scripts/hooks_usuario_plano_b.py            mostra o que mudaria
      python scripts/hooks_usuario_plano_b.py --apply    grava
      python scripts/hooks_usuario_plano_b.py --check    sai 0 se já está instalado e igual ao derivado do projeto
      python scripts/hooks_usuario_plano_b.py --uninstall  remove só as entradas deste plano
Limites: só vale no próximo reinício do processo (o Claude Code lê as configurações ao iniciar); o guard de contexto fica melhor com a pasta efetiva
(`effective_cwd`), mas a prova ao vivo dele depende de chegar ao limite; o arquivo mora no container (some se ele for reclamado).
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
import time
from pathlib import Path

MARCA = '[ -d "$R/.claude/hooks" ] || exit 0;'  # marcador estável: reconhece as entradas deste plano (inclusive instaladas à mão antes do script)
RAIZ = Path(__file__).resolve().parents[1]


def prefixo(repo: Path) -> str:
    r = str(repo)
    return f'case "$PWD" in {r}|{r}/*) exit 0;; esac; R={r}; {MARCA} '


def derivar(settings_projeto: dict, repo: Path) -> dict:
    """Mapa evento -> lista de grupos, com cada comando do projeto reescrito para rodar fora do repositório."""
    pre = prefixo(repo)
    saida: dict = {}
    for evento, grupos in (settings_projeto.get("hooks") or {}).items():
        for g in grupos:
            g2 = copy.deepcopy(g)
            for h in g2["hooks"]:
                cmd = h["command"].replace('"$CLAUDE_PROJECT_DIR', '"$R')
                if "CANAL_OBRIGATORIO_LOG=" in cmd:
                    cmd = cmd.replace("CANAL_OBRIGATORIO_LOG=", 'CLAUDE_PROJECT_DIR="$R" CANAL_OBRIGATORIO_LOG=', 1)
                else:
                    cmd = 'CLAUDE_PROJECT_DIR="$R" ' + cmd
                h["command"] = pre + cmd
            saida.setdefault(evento, []).append(g2)
    return saida


def _nosso(grupo: dict) -> bool:
    return any(MARCA in (h.get("command") or "") for h in grupo.get("hooks", []))


def mesclar(atual: dict, derivado: dict) -> dict:
    """Settings do usuário com as entradas antigas deste plano trocadas pelas derivadas; todo o resto fica igual."""
    novo = copy.deepcopy(atual)
    hooks = novo.setdefault("hooks", {})
    for ev in list(hooks):
        hooks[ev] = [g for g in hooks[ev] if not _nosso(g)]
        if not hooks[ev]:
            del hooks[ev]
    for ev, grupos in derivado.items():
        hooks.setdefault(ev, []).extend(copy.deepcopy(grupos))
    return novo


def remover(atual: dict) -> dict:
    novo = mesclar(atual, {})
    if not novo.get("hooks"):
        novo.pop("hooks", None)
    return novo


def _ler(caminho: Path) -> dict:
    if not caminho.exists():
        return {}
    return json.loads(caminho.read_text(encoding="utf-8"))  # JSON inválido levanta: nada é escrito


def _ours_only(d: dict) -> dict:
    return {ev: [g for g in gs if _nosso(g)] for ev, gs in (d.get("hooks") or {}).items() if any(_nosso(g) for g in gs)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", default=str(RAIZ), help="raiz do repositório (padrão: a deste script)")
    ap.add_argument("--home", default=str(Path.home()), help="HOME do usuário (padrão: o real; use outro só para teste)")
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--apply", action="store_true")
    modo.add_argument("--check", action="store_true")
    modo.add_argument("--uninstall", action="store_true")
    a = ap.parse_args(argv)
    repo, settings = Path(a.repo).resolve(), Path(a.home) / ".claude" / "settings.json"
    try:
        projeto = json.loads((repo / ".claude" / "settings.json").read_text(encoding="utf-8"))
        atual = _ler(settings)
    except (OSError, ValueError) as e:
        print(f"RECUSADO: não consegui ler as configurações ({e}); nada foi escrito.", file=sys.stderr)
        return 2
    derivado = derivar(projeto, repo)
    if a.check:
        ok = _ours_only(atual) == derivado
        print("INSTALADO e igual ao derivado do projeto" if ok else "AUSENTE ou diferente do derivado do projeto")
        return 0 if ok else 1
    novo = remover(atual) if a.uninstall else mesclar(atual, derivado)
    n = sum(len(g["hooks"]) for gs in _ours_only(novo).values() for g in gs)
    if novo == atual:
        print(f"Nada a mudar em {settings} ({n} hook(s) deste plano).")
        return 0
    if not (a.apply or a.uninstall):
        print(f"DRY-RUN: {settings} passaria a ter {n} hook(s) deste plano; nada foi escrito. Use --apply para gravar.")
        return 0
    if settings.exists():
        bak = settings.with_name(settings.name + ".bak-" + time.strftime("%Y%m%d%H%M%S"))
        bak.write_bytes(settings.read_bytes())
        print(f"cópia: {bak}")
    settings.parent.mkdir(parents=True, exist_ok=True)
    settings.write_text(json.dumps(novo, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(("REMOVIDO de " if a.uninstall else "GRAVADO em ") + str(settings) + ". Vale a partir do próximo reinício do processo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
