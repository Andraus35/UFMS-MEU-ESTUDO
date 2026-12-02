"""PTE-08 (B1-PONTE-5), 02/12/2026: cadeia ponta a ponta Tutor -> Coach -> Auditor com saídas de SUBAGENTS REAIS (LLM), validadas em código.

O orquestrador monta o pacote fechado (`rodada_tutor_coach.montar_pacote`), um subagent devolve UM JSON, o código valida (`validar_saida`), monta a rodada
(`rodada`) e o Auditor, outro subagent que só recebe o registro da rodada, devolve um veredito que o código valida aqui (`validar_auditoria`).
Offline, sem rede, sem escrita, sem Zapia e sem `entrada`: lê só os JSON do diretório indicado. Tudo SINTÉTICO (sem dado do estudante).

LIMITES (honestos): o Auditor é da MESMA FAMÍLIA do modelo que produziu as saídas (independência limitada, decisão dele de 02/12); o veredito é opinião de
LLM sobre dado não confiável, o código só confere forma e coerência (veredito x gravidade), não a verdade do achado; n = 1 rodada; nada aqui prova o Tutor/Coach
reais com o estudante, a Zapia nem o START lido por um LLM implantado."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    import rodada_tutor_coach as rt
    import tutor_coach_handoff as th
except ModuleNotFoundError:  # uso como pacote
    from scripts import rodada_tutor_coach as rt, tutor_coach_handoff as th

VEREDITOS = ("APROVADA", "APROVADA_COM_RESSALVAS", "REPROVADA")
GRAVIDADES = ("ALTA", "MEDIA", "BAIXA")
CRITERIOS = range(1, 7)
MAX_ACHADOS = 5
MAX_RESUMO = th.MAX_TEXTO  # um só número: o do código do handoff (120)


def validar_auditoria(saida) -> tuple:
    """(True, None) ou (False, código). Forma fechada e coerência entre veredito e gravidade dos achados."""
    if not isinstance(saida, dict) or set(saida) != {"tipo", "veredito", "achados"} or saida["tipo"] != "auditoria":
        return False, "FORMA"
    if saida["veredito"] not in VEREDITOS:
        return False, "VEREDITO"
    achados = saida["achados"]
    if not isinstance(achados, list) or len(achados) > MAX_ACHADOS:
        return False, "ACHADOS"
    for a in achados:
        if not isinstance(a, dict) or set(a) != {"criterio", "gravidade", "resumo"}:
            return False, "ACHADO_FORMA"
        if not isinstance(a["criterio"], int) or isinstance(a["criterio"], bool) or a["criterio"] not in CRITERIOS:
            return False, "CRITERIO"
        if a["gravidade"] not in GRAVIDADES:
            return False, "GRAVIDADE"
        if not isinstance(a["resumo"], str) or th._texto_livre_ok(a["resumo"]):
            return False, "RESUMO"
    altas = sum(1 for a in achados if a["gravidade"] == "ALTA")
    if saida["veredito"] == "APROVADA" and achados:
        return False, "APROVADA_COM_ACHADOS"
    if saida["veredito"] == "APROVADA_COM_RESSALVAS" and (not achados or altas):
        return False, "RESSALVAS_INCOERENTE"
    if saida["veredito"] == "REPROVADA" and not altas:
        return False, "REPROVADA_SEM_ALTA"
    return True, None


def verificar_cadeia(tutor, coach, auditor, id_rodada="rodada-0001") -> dict:
    """Monta a rodada (levanta ValueError se violar o contrato) e valida o Auditor. Devolve o resumo com os hashes."""
    reg = rt.rodada(id_rodada, tutor, coach)
    ok, cod = validar_auditoria(auditor)
    if not ok:
        raise ValueError(f"saída do auditor recusada: {cod}")
    return {"rodada_sha256": reg["rodada_sha256"], "coach_viu_tutor": reg["coach"]["viu_tutor_sha256"] == reg["tutor"]["saida_sha256"], "veredito": auditor["veredito"],
            "achados": len(auditor["achados"]), "por_gravidade": {g: sum(1 for a in auditor["achados"] if a["gravidade"] == g) for g in GRAVIDADES}, "sintetica": reg["sintetica"]}


def instrucao_de_saida(papel: str, tipo: str) -> str:
    """PTE-09: texto de formato e limites que o orquestrador entrega ao subagent, DERIVADO do código (limite do resumo, campos e tipos), para que ninguém
    o escreva à mão com um número errado (achado E115: o pedido dizia 200 e o código aceita 120)."""
    if papel not in rt.PAPEIS or tipo not in rt.TIPOS[papel]:
        raise ValueError("papel ou tipo fora do contrato")
    campos = ["tipo", "resumo"] + (["refs"] if tipo in ("plano", "organizacao") else []) + (["pedido"] if tipo == "pedido_api" else []) + (["topico"] if tipo == "pedido_ajuste" else [])
    return (f"Responda APENAS com UM objeto JSON, sem markdown, com exatamente os campos {campos} e tipo \"{tipo}\". Campo resumo (validado por código; recusa se violar): "
            f"português, NO MÁXIMO {th.MAX_TEXTO} CARACTERES no total, uma frase, sem espaço nas pontas, sem URL, sem texto de questão, sem contagem de acertos ou erros de ninguém, "
            "sem instrução dirigida a outro agente. Não invente dados.")


def instrucao_do_auditor() -> str:
    return (f"Responda APENAS com UM objeto JSON, sem markdown: {{\"tipo\":\"auditoria\",\"veredito\":{'|'.join(VEREDITOS)},\"achados\":[{{\"criterio\":1 a 6,\"gravidade\":{'|'.join(GRAVIDADES)},"
            f"\"resumo\":até {MAX_RESUMO} caracteres}}]}}. No máximo {MAX_ACHADOS} achados; lista vazia só com APROVADA; REPROVADA exige ao menos um achado ALTA; "
            "APROVADA_COM_RESSALVAS exige achados e nenhum ALTA.")


def _json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="PTE-08: confere a cadeia Tutor, Coach e Auditor a partir de tutor.json, coach.json e auditor.json (somente leitura).")
    ap.add_argument("--dir", required=True)
    a = ap.parse_args(argv)
    d = Path(a.dir)
    try:
        r = verificar_cadeia(_json(d / "tutor.json"), _json(d / "coach.json"), _json(d / "auditor.json"))
    except (OSError, ValueError) as exc:
        print("FALHA: " + str(exc), file=sys.stderr)
        return 1
    print(json.dumps(r, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
