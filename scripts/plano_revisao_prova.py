#!/usr/bin/env python3
"""RV-01: esqueleto DETERMINÍSTICO do plano de revisão até a prova (D-11: revisão em 7, 15 e 30 dias). Offline, sem rede, sem escrita, sem dado pessoal.

Entrada: cargo (523|324), data de início e data da prova (padrão 17/01/2027, edital p. 13; retificações NÃO verificadas) e `config/topics.csv`.
Saída: uma linha por dia com (a) o tópico NOVO do dia, (b) as revisões vencidas (D+7, D+15, D+30 do primeiro estudo) e (c) a fase.
Limites honestos: não decide quantidade de questões, nível nem caderno (isso é do Tutor, com evidência); não usa desempenho real; é só a grade de datas.
Fases: BASE (estudo novo) até D-8 da prova; DIAS FINAIS (D-7 a D-1): só revisão e simulado, sem tópico novo; PROVA.
Revisões que cairiam após a prova são descartadas; as que caem em dia de prova são movidas para o dia anterior.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTERVALOS = (7, 15, 30)
PROVA_PADRAO = date(2027, 1, 17)
DIAS_FINAIS = 7


def topicos(cargo: str, csv_path: Path | None = None) -> list[str]:
    """Ids dos tópicos do cargo, na ordem do arquivo (gerais primeiro, depois específicos)."""
    if cargo not in ("523", "324"):
        raise ValueError("cargo inválido: %r (use 523 ou 324)" % (cargo,))
    with (csv_path or ROOT / "config" / "topics.csv").open(encoding="utf-8", newline="") as fh:
        ids = [r["topic_id"] for r in csv.DictReader(fh) if cargo in r["cargo_ids"].split("|")]
    if not ids:
        raise ValueError("nenhum tópico para o cargo %s" % cargo)
    return ids


def plano(cargo: str, inicio: date, prova: date = PROVA_PADRAO, ids: list[str] | None = None) -> list[dict]:
    if inicio >= prova:
        raise ValueError("início deve ser anterior à prova")
    ids = list(ids) if ids is not None else topicos(cargo)
    ultimo_novo = prova - timedelta(days=DIAS_FINAIS + 1)
    dias, primeiro = [], {}
    n = (prova - inicio).days
    novos = [t for t in ids]
    for i in range(n + 1):
        d = inicio + timedelta(days=i)
        linha = {"data": d.isoformat(), "fase": "BASE", "novo": None, "revisoes": []}
        if d == prova:
            linha["fase"] = "PROVA"
        elif d > ultimo_novo:
            linha["fase"] = "DIAS_FINAIS"
        elif novos:
            t = novos.pop(0)
            linha["novo"] = t
            primeiro[t] = d
        dias.append(linha)
    por_data = {l["data"]: l for l in dias}
    for t, d0 in primeiro.items():
        for k in INTERVALOS:
            alvo = d0 + timedelta(days=k)
            if alvo >= prova:
                alvo = prova - timedelta(days=1)
                if alvo <= d0:
                    continue
            por_data[alvo.isoformat()]["revisoes"].append({"topico": t, "intervalo_dias": k})
    return dias


def resumo(dias: list[dict], ids: list[str]) -> dict:
    cobertos = {l["novo"] for l in dias if l["novo"]}
    return {"dias": len(dias), "topicos": len(ids), "topicos_sem_estudo_novo": [t for t in ids if t not in cobertos],
            "revisoes": sum(len(l["revisoes"]) for l in dias)}


def titulos(csv_path: Path | None = None) -> dict:
    with (csv_path or ROOT / "config" / "topics.csv").open(encoding="utf-8", newline="") as fh:
        return {r["topic_id"]: r["titulo"] for r in csv.DictReader(fh)}


def texto(dias: list[dict], tit: dict) -> str:
    """Uma linha por dia, legível; só ids e títulos do edital, sem quantidade de questões."""
    nome = lambda t: "%s (%s)" % (t, tit.get(t, "?"))
    saida = []
    for l in dias:
        partes = []
        if l["novo"]:
            partes.append("NOVO: " + nome(l["novo"]))
        if l["revisoes"]:
            partes.append("REVISAR: " + "; ".join("%s D+%d" % (r["topico"], r["intervalo_dias"]) for r in l["revisoes"]))
        if l["fase"] == "PROVA":
            partes.append("PROVA")
        elif not partes:
            partes.append("livre (simulado ou reforço, a critério do Tutor)")
        saida.append("%s [%s] %s" % (l["data"], l["fase"], " | ".join(partes)))
    return "\n".join(saida)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cargo", required=True, choices=("523", "324"))
    ap.add_argument("--inicio", required=True, type=date.fromisoformat)
    ap.add_argument("--prova", default=PROVA_PADRAO, type=date.fromisoformat)
    ap.add_argument("--texto", action="store_true", help="saída legível em vez de JSON")
    a = ap.parse_args(argv)
    ids = topicos(a.cargo)
    dias = plano(a.cargo, a.inicio, a.prova, ids)
    if a.texto:
        print(texto(dias, titulos()))
        return 0
    print(json.dumps({"resumo": resumo(dias, ids), "dias": dias}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
