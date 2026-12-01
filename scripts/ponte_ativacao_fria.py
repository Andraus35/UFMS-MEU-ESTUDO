"""PTE-07 (01/12/2026): contabilidade da hipótese de ATIVAÇÃO FRIA da ponte (a 1ª ativação depois de um intervalo parado falha mais do que as seguintes).

Contabiliza o histórico de execuções (formato de `ponte_chamador.ler_execucoes`) por CÓDIGO de resultado, por POSIÇÃO na rodada (ordem dos ids `eng-9NNN` dentro da rodada) e por
INTERVALO desde a execução anterior. Quando a posição e o tipo de prompt coincidem em todas as execuções (kits de três comandos sempre na ordem fonte, contraprova, questão), a
hipótese NÃO é testável: o relatório diz isso em vez de concluir. As rodadas de UM comando isolado (n1k em diante) só quebram a coincidência se houver OUTRO prompt na posição 1 (ou a fonte depois de outro comando): repetir só a fonte isolada NÃO separa.

Descritivo: NENHUM limiar daqui decide nada nem libera o G4 (os limites do G4 e da amostra são os aprovados por ele em `config/`). O corte de intervalo é a MEDIANA do que foi observado
(sem número inventado). Com n pequeno os números não provam; o relatório traz as contagens e o aviso de n. Autorrelato da Zapia (B).
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import ponte_amostra_guardas as guardas
    import ponte_chamador as chamador
except ModuleNotFoundError:  # uso como pacote
    from scripts import ponte_amostra_guardas as guardas, ponte_chamador as chamador

_ENG = re.compile(r"^eng-(\d+)$")
N_MINIMO_DESCRITIVO = 10  # só para o AVISO de n; não é limiar de decisão


def _hora(valor):
    return guardas._hora(valor)


def _numero(pedido):
    m = _ENG.match(pedido) if isinstance(pedido, str) else None
    return int(m.group(1)) if m else None


def enriquecer(execucoes) -> list:
    """Cada execução com `posicao` (1 = primeira da rodada), `rodada_isolada` (rodada de um só comando) e `intervalo_s` (desde a execução anterior; None na primeira)."""
    itens = [dict(e) for e in execucoes]
    por_rodada = {}
    for e in itens:
        por_rodada.setdefault(e.get("rodada"), []).append(e)
    for lista in por_rodada.values():
        # a posição vem da ordem dos ids; sem id legível em algum item, a ordem cai para o horário
        ordem = sorted(lista, key=lambda e: (_numero(e.get("pedido_eng")) is None, _numero(e.get("pedido_eng")) or 0, str(e.get("em"))))
        for k, e in enumerate(ordem, start=1):
            e["posicao"], e["rodada_isolada"] = k, len(lista) == 1
    com_hora = sorted((e for e in itens if e.get("em")), key=lambda e: _hora(e["em"]))
    anterior = None
    for e in com_hora:
        t = _hora(e["em"])
        e["intervalo_s"] = None if anterior is None else int((t - anterior).total_seconds())
        anterior = t
    for e in itens:
        e.setdefault("intervalo_s", None)
    return itens


def _falhou(e) -> bool:
    return guardas.classificar(e) in ("AMBIENTE", "CONTEUDO", "GRAVE")


def _taxa(lista) -> dict:
    return {"n": len(lista), "falhas": sum(1 for e in lista if _falhou(e))}


def _por(itens, chave) -> dict:
    saida = {}
    for e in itens:
        saida.setdefault(str(chave(e)), []).append(e)
    return {k: _taxa(v) for k, v in sorted(saida.items())}


def confusao_posicao_prompt(itens) -> bool:
    """True se cada posição tem UM só tipo de prompt e cada tipo UMA só posição (posição e tipo inseparáveis): a hipótese não é testável com estes dados."""
    pos_para_tipos, tipo_para_pos = {}, {}
    for e in itens:
        if e.get("prompt") is None:
            continue
        pos_para_tipos.setdefault(e["posicao"], set()).add(e["prompt"])
        tipo_para_pos.setdefault(e["prompt"], set()).add(e["posicao"])
    return all(len(v) == 1 for v in pos_para_tipos.values()) and all(len(v) == 1 for v in tipo_para_pos.values())


def relatorio(execucoes) -> dict:
    itens = enriquecer(execucoes)
    codigos = {}
    for e in itens:
        chave = guardas.classificar(e) + (":" + str(e["codigo_parada"]) if e.get("codigo_parada") else "")
        codigos[chave] = codigos.get(chave, 0) + 1
    gaps = [e["intervalo_s"] for e in itens if e.get("intervalo_s") is not None]
    corte = statistics.median(gaps) if gaps else None
    por_gap = None
    if corte is not None:
        por_gap = {"corte_mediana_s": corte, "intervalo_maior_que_a_mediana": _taxa([e for e in itens if (e.get("intervalo_s") or 0) > corte]),
                   "intervalo_ate_a_mediana": _taxa([e for e in itens if e.get("intervalo_s") is not None and e["intervalo_s"] <= corte])}
    confuso = confusao_posicao_prompt(itens)
    avisos = []
    if confuso:
        avisos.append("posição e tipo de prompt coincidem: a hipótese de ativação fria NÃO é testável com este histórico: rodar também um outro prompt na posição 1 (comando isolado) ou a fonte depois de outro comando")
    if len(itens) < N_MINIMO_DESCRITIVO:
        avisos.append(f"n = {len(itens)} (< {N_MINIMO_DESCRITIVO}): contagem descritiva, não prova")
    avisos.append("autorrelato da Zapia (B); nada aqui libera o G4")
    return {"n": len(itens), "por_codigo": dict(sorted(codigos.items())), "por_posicao": _por(itens, lambda e: e["posicao"]),
            "por_prompt": _por([e for e in itens if e.get("prompt")], lambda e: e["prompt"]), "por_rodada_isolada": _por(itens, lambda e: e["rodada_isolada"]),
            "por_intervalo": por_gap, "posicao_e_prompt_confundidos": confuso, "testavel": not confuso, "avisos": avisos}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="PTE-07: contabilidade descritiva da hipótese de ativação fria (somente leitura).")
    p.add_argument("--entrada", required=True, help="clone do repositório `entrada`")
    a = p.parse_args(argv)
    print(json.dumps(relatorio(chamador.ler_execucoes(Path(a.entrada))), ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
