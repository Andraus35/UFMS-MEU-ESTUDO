#!/usr/bin/env python3
"""Gate determinístico de VALIDAÇÃO ENTRE LOTES (02/12/2026, pedido do proprietário; frente B9, E118).

Máxima do proprietário (02/12/2026): **o LLM é livre na cognição probabilística, mas só entrega por gates determinísticos**. Aqui isso vira regra checável do plano:
num bloco marcado `validacao_entre_lotes` de `state/BLOCOS.json` os lotes (`planejados`) formam uma CADEIA e nenhum lote começa sem o anterior validado.

Regras (todas por código, sem rede, sem escrita):
 R1 o bloco declara o `principio` e cada lote tem `gates` (id, regra, comando) e o caminho de `validacao_do_lote` no padrão `docs/governanca/E###_FLX_<letra>_VALIDADO.md`;
 R2 cada lote depende do ANTERIOR (cadeia sem atalho);
 R3 `em_andamento` ou `validado` só com TODOS os lotes de que depende `validado`;
 R4 no máximo UM lote `em_andamento`;
 R5 `validado` exige o arquivo de validação do lote, o recibo (PR inteiro, head de 40 hex, CI `success`), a lista de testes e `gates_executados` com PASS para CADA gate do lote;
 R6 `em_andamento` ou `validado` exige as decisões dele daquele lote (`decisoes_dele`) respondidas;
 R8 NA EXECUÇÃO REAL, não só na construção: o bloco declara `saidas_probabilisticas` (tudo o que um LLM produz no fluxo) e CADA uma tem `gate_de_execucao` (o que a valida a cada
    execução), `gate_script` (o arquivo que o implementa) e `falha: fechada` (sem PASS, nenhum efeito externo); cada lote que produz saída tem a sua coberta;
 R9 lote `validado` exige que o `gate_script` de cada saída dele exista no repositório (o gate de execução foi construído, não só descrito);
 R7 o `scope` ativo de `state/WORKFLOW.json` que cita um lote do bloco precisa nomear o lote `em_andamento` e só ele; lote `em_andamento` com o scope ativo fora do bloco é divergência
    (nada de frente paralela).

LIMITES (honestos): prova ordem, presença e forma dos registros; NÃO prova que a CI do recibo foi verde (isso é do `single_flow_gate.py --remote`), nem que a validação é boa,
nem que o lote real executou os gates (o recibo é declarado; a conferência remota e a revisão humana fecham isso). Um recibo falso BEM FORMADO passa neste gate.

Uso: python scripts/lote_validacao_gate.py --check [--root RAIZ]   (saída 0 = OK; 1 = falha)"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ESTADOS = ("planejado", "em_andamento", "validado")
_VALIDACAO = re.compile(r"^docs/governanca/E\d{3}_FLX_[A-Z]_VALIDADO\.md$")
_HEAD = re.compile(r"^[0-9a-f]{40}$")
_LOTE = re.compile(r"\bFLX-[A-Z]\b")


def _blocos_com_cadeia(blocos: dict) -> list:
    return [b for b in blocos.get("blocos", []) if isinstance(b, dict) and b.get("validacao_entre_lotes") is True]


def verificar(blocos: dict, workflow: dict, root: Path = ROOT) -> list:
    """Pura (só lê arquivos de validação): lista de problemas; vazia quando a cadeia está correta."""
    erros = []
    root = Path(root)
    scope = str(((workflow or {}).get("active") or {}).get("scope") or "")
    em_andamento_global = []
    for b in _blocos_com_cadeia(blocos):
        bid = b.get("id", "?")
        if not isinstance(b.get("principio"), str) or not b["principio"].strip():
            erros.append(f"{bid}: sem `principio` (LLM livre na cognição, entrega por gate determinístico)")
        lotes = b.get("planejados") or []
        ids = [x.get("id") for x in lotes]
        if not lotes or len(ids) != len(set(ids)):
            erros.append(f"{bid}: lotes ausentes ou repetidos")
            continue
        estado = {x["id"]: x.get("estado") for x in lotes}
        decisoes = [d for d in (b.get("decisoes_dele") or []) if isinstance(d, dict)]
        saidas = [s for s in (b.get("saidas_probabilisticas") or []) if isinstance(s, dict)]
        if not saidas:
            erros.append(f"{bid}: sem `saidas_probabilisticas` (matriz saída do LLM -> gate de execução)")
        for s in saidas:
            if not all(isinstance(s.get(k), str) and s[k].strip() for k in ("id", "produzida_por", "gate_de_execucao", "gate_script")) or s.get("lote") not in ids or s.get("falha") != "fechada":
                erros.append(f"{bid}: saída probabilística {s.get('id')} sem produtor, gate de execução, script, lote válido ou `falha: fechada`")
        for i_, lote_ in enumerate(lotes):
            if lote_.get("produz_saida_probabilistica") is True and not any(s.get("lote") == lote_["id"] for s in saidas):
                erros.append(f"{lote_['id']}: produz saída probabilística sem gate de execução na matriz")
        for i, x in enumerate(lotes):
            lid = x["id"]
            if estado[lid] not in ESTADOS:
                erros.append(f"{lid}: estado fora de {ESTADOS}")
                continue
            gates = x.get("gates")
            if not isinstance(gates, list) or not gates or not all(isinstance(g, dict) and all(isinstance(g.get(k), str) and g[k].strip() for k in ("id", "regra", "comando")) for g in gates):
                erros.append(f"{lid}: sem gates determinísticos (id, regra e comando)")
                gates = []
            elif len({g["id"] for g in gates}) != len(gates):
                erros.append(f"{lid}: gates com id repetido")
            if not _VALIDACAO.fullmatch(str(x.get("validacao_do_lote") or "")):
                erros.append(f"{lid}: `validacao_do_lote` fora do padrão docs/governanca/E###_FLX_<letra>_VALIDADO.md")
            if i > 0 and lotes[i - 1]["id"] not in (x.get("depende_de") or []):
                erros.append(f"{lid}: não depende do lote anterior {lotes[i - 1]['id']} (cadeia sem atalho)")
            if estado[lid] in ("em_andamento", "validado"):
                for d in x.get("depende_de") or []:
                    if estado.get(d) != "validado":
                        erros.append(f"{lid}: {estado[lid]} sem o lote {d} validado")
                for d in decisoes:
                    if d.get("lote") == lid and (d.get("estado") != "respondida" or not str(d.get("resposta") or "").strip()):
                        erros.append(f"{lid}: {estado[lid]} com a decisão dele {d.get('id')} ainda não respondida")
            if estado[lid] == "em_andamento":
                em_andamento_global.append(lid)
            if estado[lid] == "validado":
                if not (root / str(x.get("validacao_do_lote") or "-")).is_file():
                    erros.append(f"{lid}: validado sem o arquivo de validação do lote")
                r = x.get("recibo")
                if not (isinstance(r, dict) and isinstance(r.get("pr"), int) and not isinstance(r["pr"], bool) and r["pr"] > 0 and _HEAD.fullmatch(str(r.get("head")))
                        and r.get("ci") == "success" and isinstance(r.get("testes"), list) and r["testes"] and all(isinstance(t, str) and t.strip() for t in r["testes"])):
                    erros.append(f"{lid}: validado sem recibo completo (pr, head de 40 hex, ci success e testes)")
                for s in saidas:
                    if s.get("lote") == lid and not (root / str(s.get("gate_script") or "-")).is_file():
                        erros.append(f"{lid}: validado sem o script do gate de execução da saída {s.get('id')}")
                ex = x.get("gates_executados")
                if not (isinstance(ex, dict) and gates and all(ex.get(g["id"]) == "PASS" for g in gates)):
                    erros.append(f"{lid}: validado sem PASS em cada gate do lote")
        if len(em_andamento_global) > 1:
            erros.append(f"{bid}: mais de um lote em andamento ({', '.join(em_andamento_global)})")
        nomeados = set(_LOTE.findall(scope)) & set(ids) if "B9-FLUXO" in scope or any(i in scope for i in ids) else set()
        if nomeados and nomeados != set(em_andamento_global):
            erros.append(f"{bid}: o scope ativo nomeia {sorted(nomeados)} mas o lote em andamento é {em_andamento_global or 'nenhum'}")
        if em_andamento_global and not nomeados:
            erros.append(f"{bid}: lote {em_andamento_global} em andamento e o scope ativo do WORKFLOW não o nomeia (frente paralela)")
    return erros


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Gate de validação entre lotes (somente leitura).")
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
    if not _blocos_com_cadeia(blocos):
        erros.append("nenhum bloco com `validacao_entre_lotes` (a cadeia B9 sumiu do plano)")
    if erros:
        print("FALHA: " + "; ".join(erros), file=sys.stderr)
        return 1
    print("OK: cadeia de lotes validada entre si (" + ", ".join(b["id"] for b in _blocos_com_cadeia(blocos)) + ")")
    return 0


if __name__ == "__main__":
    sys.exit(main())
