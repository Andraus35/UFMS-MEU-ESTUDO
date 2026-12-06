#!/usr/bin/env python3
"""Auditoria PLANEJADO x LIGADO do piloto (06/12/2026, pedido do proprietario). Somente leitura, sem rede, sem escrita, sem dado pessoal.

Le `config/piloto_auditoria.json` e confere, por codigo, que cada item do plano diz a verdade sobre si:
  R1 estado valido, id unico, etapa do piloto valida e `plano` e `limite` preenchidos;
  R2 todo caminho citado (codigo, testes, documentos, prova real) EXISTE no checkout;
  R3 coerencia do estado: DOCUMENTADO nao tem codigo; CODIGO_OFFLINE tem codigo e teste e nenhuma prova real; PROVADO_* tem codigo e prova real existente;
  R4 todo item que nao e PROVADO_REAL aponta uma tarefa `PIL-*` que existe na fila de `state/WORKFLOW.json` (insumo documentado nao se perde sem tarefa);
  R5 toda tarefa `PIL-*` PENDENTE da fila (entregavel ainda inexistente) e citada por pelo menos um item, e cada etapa F1 a F9 e POS tem pelo menos um item.
Uso: python scripts/auditoria_piloto.py --check | --md     (--md imprime o relatorio em Markdown, ordem deterministica)
Limite: prova coerencia e existencia de artefatos, NAO que o codigo funcione no real nem que o autorrelato seja verdadeiro.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ESTADOS = ("DOCUMENTADO", "CODIGO_OFFLINE", "PROVADO_REAL_PARCIAL", "PROVADO_REAL")
CHAVES = {"id", "componente", "plano", "estado", "codigo", "documentos", "testes", "prova_real", "limite", "etapa", "tarefa"}


def carregar(raiz: Path = ROOT):
    return json.loads((raiz / "config" / "piloto_auditoria.json").read_text(encoding="utf-8"))


def _fila(raiz: Path = ROOT):
    w = json.loads((raiz / "state" / "WORKFLOW.json").read_text(encoding="utf-8"))
    return w.get("work_queue", [])


def ids_da_fila(raiz: Path = ROOT):
    return [i["id"] for i in _fila(raiz)]


def pendentes_pil(raiz: Path = ROOT):
    """Tarefas PIL-* cujo entregavel ainda nao existe (as concluidas nao precisam ser citadas)."""
    return [i["id"] for i in _fila(raiz) if i["id"].startswith("PIL-") and not (raiz / i.get("deliverable", "")).is_file()]


def conferir(dados: dict, raiz: Path = ROOT, fila=None, pendentes=None) -> list:
    erros = []
    itens = dados.get("itens")
    if not isinstance(itens, list) or not itens:
        return ["sem itens"]
    etapas = set(dados.get("etapas_do_piloto", []))
    fila = ids_da_fila(raiz) if fila is None else list(fila)
    pendentes = pendentes_pil(raiz) if pendentes is None else list(pendentes)
    vistos, tarefas_usadas, etapas_usadas = set(), set(), set()
    for it in itens:
        i = it.get("id", "?")
        if not isinstance(it, dict) or set(it) - CHAVES or not {"id", "componente", "plano", "estado", "codigo", "testes", "prova_real", "limite", "etapa", "tarefa"} <= set(it):
            erros.append(f"{i}: chaves fora do formato")
            continue
        if i in vistos:
            erros.append(f"{i}: id repetido")
        vistos.add(i)
        if it["estado"] not in ESTADOS:
            erros.append(f"{i}: estado invalido")
        if it["etapa"] not in etapas:
            erros.append(f"{i}: etapa invalida")
        etapas_usadas.add(it["etapa"])
        for campo in ("plano", "limite", "componente"):
            if not isinstance(it[campo], str) or not it[campo].strip():
                erros.append(f"{i}: {campo} vazio")
        docs = it.get("documentos", [])
        caminhos = list(it["codigo"]) + list(it["testes"]) + list(docs) + ([it["prova_real"]] if it["prova_real"] else [])
        for c in caminhos:
            if not isinstance(c, str) or c.startswith("/") or ".." in c or not (raiz / c).is_file():
                erros.append(f"{i}: caminho inexistente ou invalido: {c}")
        est = it["estado"]
        if est == "DOCUMENTADO" and (it["codigo"] or it["prova_real"] or not docs):
            erros.append(f"{i}: DOCUMENTADO exige zero codigo, zero prova real e ao menos um documento")
        if est == "CODIGO_OFFLINE" and (not it["codigo"] or not it["testes"] or it["prova_real"]):
            erros.append(f"{i}: CODIGO_OFFLINE exige codigo e teste e nenhuma prova real")
        if est in ("PROVADO_REAL_PARCIAL", "PROVADO_REAL") and (not it["codigo"] or not it["prova_real"]):
            erros.append(f"{i}: {est} exige codigo e prova real")
        if est != "PROVADO_REAL":
            if not (isinstance(it["tarefa"], str) and it["tarefa"].startswith("PIL-")):
                erros.append(f"{i}: item nao provado sem tarefa PIL-*")
            elif it["tarefa"] not in fila:
                erros.append(f"{i}: tarefa {it['tarefa']} ausente da fila do WORKFLOW")
            tarefas_usadas.add(it["tarefa"])
    for t in pendentes:
        if t not in tarefas_usadas:
            erros.append(f"tarefa pendente {t} da fila nao e citada por nenhum item")
    for e in sorted(etapas - etapas_usadas):
        erros.append(f"etapa {e} sem nenhum item")
    return erros


def relatorio(dados: dict) -> str:
    itens = dados["itens"]
    cont = {e: sum(1 for i in itens if i["estado"] == e) for e in ESTADOS}
    out = ["# Auditoria planejado x ligado (gerada por `scripts/auditoria_piloto.py --md`)", "",
           "Contagem: " + ", ".join(f"{e} {n}" for e, n in cont.items()) + f"; total {len(itens)}.", "",
           "| Item | Componente | Plano | Estado | Etapa do piloto | Tarefa | Limite |", "|---|---|---|---|---|---|---|"]
    for i in itens:
        out.append(f"| {i['id']} | {i['componente']} | {i['plano']} | **{i['estado']}** | {i['etapa']} | {i['tarefa']} | {i['limite']} |")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--md", action="store_true")
    a = ap.parse_args(argv)
    dados = carregar()
    if a.md:
        sys.stdout.write(relatorio(dados))
        return 0
    erros = conferir(dados)
    if erros:
        print("FALHA: auditoria do piloto:\n  " + "\n  ".join(erros), file=sys.stderr)
        return 1
    print(f"OK: auditoria do piloto ({len(dados['itens'])} itens; fila com as tarefas PIL-*)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
