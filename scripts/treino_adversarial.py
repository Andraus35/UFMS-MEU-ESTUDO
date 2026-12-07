#!/usr/bin/env python3
"""Treino adversarial do Coach (PIL-07, S17-R8): gerador e validador OFFLINE de itens SINTETICOS contra as 6 tecnicas de inducao de duvida da banca.

O catalogo e analitico e de treino: NAO e regra de correcao nem previsao de prova. O item gerado e SINTETICO, tem gabarito verificavel por construcao
(a afirmativa-base e verdadeira e esta no trecho da fonte; a transformacao a torna errada), justificativa e fonte, e NUNCA e atribuido a banca (COACH-INTEL-004).
Nada aqui chama LLM, rede ou dado do estudante. Limite: prova a estrutura e o gabarito por construcao; NAO prova que o item reproduz o estilo de uma banca real,
que o treino melhora o desempenho na prova ou que a transformacao seja a unica leitura possivel (juizo humano).
Uso: python scripts/treino_adversarial.py --catalogo | --check ENTRADA.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import content_filters as cf  # noqa: E402

# tecnica -> codigos da matriz de erros (S17-R8, secao 9 do documento canonico)
TECNICAS = {
    "contradicao": ("REL", "NEG"),
    "extrapolacao": ("EXT",),
    "limitar_restringir": ("SEM", "QNT", "CON"),
    "acrescentar_opiniao": ("INV",),
    "tangenciamento": ("TAN",),
    "ambiguidade": ("REL", "SEM"),
}
ATRIBUICAO = "sintetica_nao_atribuida_a_banca"
ROTULO = "ITEM SINTETICO DE TREINO (nao e questao de banca)"
CHAVES = {"tecnica", "ligacao_matriz", "enunciado", "gabarito", "justificativa", "fonte", "base", "atribuicao", "rotulo", "sintetica"}
EXTRA_OBRIGATORIO = {"contradicao": "alvo", "limitar_restringir": "alvo", "tangenciamento": "vizinho", "ambiguidade": "segunda"}


def _fonte_ok(fonte) -> bool:
    return (isinstance(fonte, dict) and set(fonte) == {"doc", "pagina", "trecho"} and isinstance(fonte["doc"], str) and fonte["doc"].strip()
            and type(fonte["pagina"]) is int and fonte["pagina"] > 0 and isinstance(fonte["trecho"], str) and fonte["trecho"].strip())


def gerar(base: str, fonte: dict, tecnica: str, **extra) -> dict:
    """`base`: afirmativa VERDADEIRA contida em `fonte["trecho"]`. Levanta ValueError em qualquer entrada fora do contrato. Determinista."""
    if tecnica not in TECNICAS:
        raise ValueError("tecnica fora do catalogo")
    if not isinstance(base, str) or not base.strip() or not _fonte_ok(fonte) or base not in fonte["trecho"]:
        raise ValueError("base ausente ou fora do trecho da fonte")
    base = base.strip().rstrip(".")
    ex = extra.get(EXTRA_OBRIGATORIO.get(tecnica, ""), None)
    if tecnica in EXTRA_OBRIGATORIO and (not isinstance(ex, str) or not ex.strip()):
        raise ValueError(f"a tecnica {tecnica} exige o parametro {EXTRA_OBRIGATORIO[tecnica]}")
    if tecnica in ("contradicao", "limitar_restringir") and ex not in base:
        raise ValueError("o alvo precisa estar na base")
    if tecnica == "contradicao":
        enun, why = base.replace(ex, "nao " + ex, 1), f"inverte a afirmativa da fonte inserindo 'nao' antes de '{ex}'"
    elif tecnica == "limitar_restringir":
        enun, why = base.replace(ex, "exclusivamente " + ex, 1), f"restringe o alcance com 'exclusivamente' antes de '{ex}'; a fonte nao limita assim"
    elif tecnica == "extrapolacao":
        enun, why = base + ", inclusive em qualquer outra hipotese nao prevista no texto", "estende alem do que a fonte afirma"
    elif tecnica == "acrescentar_opiniao":
        enun, why = base + ", o que e, a rigor, a melhor solucao possivel", "acrescenta juizo de valor que a fonte nao contem"
    elif tecnica == "tangenciamento":
        enun, why = base + ". " + ex.strip().rstrip(".") + ", razao pela qual a afirmativa se aplica", "troca o ponto perguntado por tema vizinho, sem responder ao item"
    else:  # ambiguidade: duas proposicoes unidas; basta uma errada para o item todo ser errado
        enun, why = base + " e " + ex.strip().rstrip("."), "une duas proposicoes e a segunda nao consta da fonte; o item so e certo se ambas forem"
    if enun == base:
        raise ValueError("a transformacao nao mudou a afirmativa")
    item = {"tecnica": tecnica, "ligacao_matriz": list(TECNICAS[tecnica]), "enunciado": enun + ".", "gabarito": "Errado", "justificativa": why,
            "fonte": fonte, "base": base + ".", "atribuicao": ATRIBUICAO, "rotulo": ROTULO, "sintetica": True}
    problemas = validar(item)
    if problemas:
        raise ValueError("item gerado reprovado: " + ",".join(problemas))
    return item


def validar(item) -> list:
    """Lista de codigos de problema ([] = estrutura e gabarito por construcao conferidos)."""
    if not isinstance(item, dict) or set(item) != CHAVES:
        return ["FORMATO"]
    p = []
    if item["tecnica"] not in TECNICAS or item["ligacao_matriz"] != list(TECNICAS.get(item["tecnica"], ())):
        p.append("TECNICA_OU_LIGACAO")
    if item["sintetica"] is not True or item["atribuicao"] != ATRIBUICAO or item["rotulo"] != ROTULO:
        p.append("NAO_SINTETICA")
    if item["gabarito"] != "Errado":
        p.append("GABARITO")  # por construcao a transformacao torna a afirmativa errada
    if not _fonte_ok(item["fonte"]) or not isinstance(item["base"], str) or item["base"].rstrip(".") not in item["fonte"]["trecho"]:
        p.append("FONTE")
    if not isinstance(item["justificativa"], str) or not item["justificativa"].strip():
        p.append("JUSTIFICATIVA")
    enun = item["enunciado"]
    if not isinstance(enun, str) or not enun.strip() or enun == item["base"] or enun.rstrip(".") == str(item["base"]).rstrip("."):
        p.append("ENUNCIADO")
    for campo in ("enunciado", "justificativa", "base"):
        t = item[campo]
        if isinstance(t, str) and (cf.tem_url(t) or cf.instrucao_embutida(t)):
            p.append("FILTRO_" + campo.upper())
    return p


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--catalogo", action="store_true")
    g.add_argument("--check", metavar="ENTRADA.json")
    a = ap.parse_args(argv)
    if a.catalogo:
        print(json.dumps(TECNICAS, ensure_ascii=False, indent=1))
        return 0
    try:
        item = json.loads(Path(a.check).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        print("RECUSADO: arquivo ilegivel", file=sys.stderr)
        return 1
    p = validar(item)
    print("OK: item sintetico conferido" if not p else "REPROVADO: " + ",".join(p))
    return 0 if not p else 2


if __name__ == "__main__":
    sys.exit(main())
