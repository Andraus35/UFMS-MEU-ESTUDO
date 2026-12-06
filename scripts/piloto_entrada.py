#!/usr/bin/env python3
"""RT (piloto, S11): monta, OFFLINE, as DUAS entradas do piloto a partir dos números manuais do proprietário (S11-R5).

  recomendacao: evento `caderno_recomendado` (tópicos do edital, id do caderno na plataforma), SEM a marca de sintético;
  resultado:    evento `attempt_recorded` (total, acertos, erros, não respondidas, data, resultado por tópico), ligado à recomendação.

Cada entrada passa pelas MESMAS etapas de forma, esquema e filtro do portão (`promotion_gate.parse_entry`, `check_schema`, `check_filter`) antes de ser gravada,
para o defeito aparecer aqui e não no fluxo. Os números do proprietário entram por um ARQUIVO LOCAL FORA DO REPOSITÓRIO (`--dados`); este script não lê rede, não lê
credencial, não imprime os números e só grava o arquivo pedido em `--saida`. Recusa gravar `--saida` ou ler `--dados` dentro do repositório. Não liga flag, não abre janela e não
promove nada: quem promove é o fluxo, na janela aprovada (PJ).
Limite: o `comando_hash` é derivado do evento; a origem Tutor NÃO é provada (S6-R7). O hash prova integridade, não autoria.

Uso:  python scripts/piloto_entrada.py recomendacao --dados ~/piloto/dados.json --saida ~/piloto/entrada-rec.json
      python scripts/piloto_entrada.py resultado    --dados ~/piloto/dados.json --saida ~/piloto/entrada-res.json
`dados.json` (exemplo; valores só no seu aparelho): {"agora":"2026-12-10T10:00:00-04:00","caderno_id":"<id na plataforma>","topic_ids":["GER-LEG"],
"convencao":"answered_excludes_unanswered","respondidas":18,"nao_respondidas":2,"acertos":12,"erros":6,"resultado_por_topico":[{"topic_id":"GER-LEG","attempted":18,"correct":12}],
"tentativa_em":"2026-12-10T09:30:00-04:00"}
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import gp1_ingestion as gp1  # noqa: E402
import promotion_gate as pg  # noqa: E402
from core import topic_rows  # noqa: E402

CONVENCOES = tuple(sorted(gp1.ANSWERED_CONVENTIONS))
CHAVES_RECOMENDACAO = {"agora", "caderno_id", "topic_ids"}
CHAVES_RESULTADO = CHAVES_RECOMENDACAO | {"convencao", "respondidas", "nao_respondidas", "acertos", "erros", "resultado_por_topico", "tentativa_em"}


class DadosInvalidos(ValueError):
    pass


def _carimbo(agora: str) -> str:
    try:
        quando = pg.datetime.fromisoformat(agora)
    except (TypeError, ValueError):
        raise DadosInvalidos("agora inválido (use ISO 8601 com fuso)") from None
    if quando.utcoffset() is None:
        raise DadosInvalidos("agora sem fuso")
    return quando.strftime("%Y%m%dT%H%M%S")


def _confere_chaves(dados: dict, esperadas: set, obrigatorias: set):
    if not isinstance(dados, dict) or set(dados) - esperadas or not obrigatorias <= set(dados):
        raise DadosInvalidos("chaves de --dados fora do formato")


def _entrada(evento: dict, rotulo: str) -> bytes:
    evento["event_id"] = pg.derive_event_id(evento)
    entrada = {"entrada_versao": pg.ENTRY_VERSION, "evento": evento,
               "origem": {"agente": "tutor", "escritor": pg.DELIVERER,
                          "comando_hash": hashlib.sha256(("piloto:" + rotulo + ":" + evento["event_id"]).encode("utf-8")).hexdigest()}}
    return json.dumps(entrada, ensure_ascii=False, sort_keys=True).encode("utf-8")


def _valida(bruto: bytes, contexto: list):
    verificada = pg.parse_entry(bruto)
    if verificada.get(pg.SYNTHETIC_KEY):
        raise DadosInvalidos("a entrada do piloto não leva a marca de sintético")
    pg.check_filter(verificada)
    return pg.check_schema(verificada["evento"], contexto, topic_rows(ROOT))


def recomendacao(dados: dict) -> tuple:
    _confere_chaves(dados, CHAVES_RESULTADO, CHAVES_RECOMENDACAO)  # o mesmo `dados.json` serve às duas entradas; só as 3 chaves da recomendação são usadas aqui
    carimbo = _carimbo(dados["agora"])
    if not isinstance(dados["caderno_id"], str) or not dados["caderno_id"].strip():
        raise DadosInvalidos("caderno_id ausente")
    evento = {"type": "caderno_recomendado", "timestamp": dados["agora"], "caderno_id": dados["caderno_id"],
              "recommendation_id": "PILOTO-" + carimbo, "topic_ids": list(dados["topic_ids"])}
    bruto = _entrada(evento, "recomendacao")
    return f"piloto-recomendacao-{carimbo}.json", bruto, _valida(bruto, [])


def resultado(dados: dict) -> tuple:
    _confere_chaves(dados, CHAVES_RESULTADO, CHAVES_RESULTADO)
    carimbo = _carimbo(dados["agora"])
    if dados["convencao"] not in CONVENCOES:
        raise DadosInvalidos("convenção de contagem ausente ou inválida")
    rec_evento = {"type": "caderno_recomendado", "timestamp": dados["agora"], "caderno_id": dados["caderno_id"],
                  "recommendation_id": "PILOTO-" + carimbo, "topic_ids": list(dados["topic_ids"])}
    rec_evento["event_id"] = pg.derive_event_id(rec_evento)
    relatorio = {"reported_answered": dados["respondidas"], "reported_unanswered": dados["nao_respondidas"],
                 "correct": dados["acertos"], "incorrect": dados["erros"],
                 "event_id": "x", "attempt_id": "PILOTO-TENT-" + carimbo, "recommendation_id": rec_evento["recommendation_id"],
                 "recorded_at": dados["agora"], "attempt_at": dados["tentativa_em"], "platform_notebook_id": dados["caderno_id"],
                 "source_ref": "entrada-manual-proprietario", "topic_results": list(dados["resultado_por_topico"])}
    try:
        norm = gp1.normalize_external_report(relatorio, dados["convencao"])
    except ValueError as exc:
        raise DadosInvalidos(str(exc)) from None
    if norm.get("decision") != "normalized":
        raise DadosInvalidos("convenção não confirmada")
    evento = dict(norm["event"])
    bruto = _entrada(evento, "resultado")
    return f"piloto-resultado-{carimbo}.json", bruto, _valida(bruto, [rec_evento])


def _fora_do_repo(caminho: Path) -> Path:
    p = caminho.expanduser().resolve()
    if ROOT == p or ROOT in p.parents:
        raise DadosInvalidos("use um caminho FORA do repositório (os números não podem ficar no checkout)")
    return p


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("modo", choices=("recomendacao", "resultado"))
    ap.add_argument("--dados", required=True)
    ap.add_argument("--saida", required=True)
    a = ap.parse_args(argv)
    try:
        dados_p, saida_p = _fora_do_repo(Path(a.dados)), _fora_do_repo(Path(a.saida))
        dados = json.loads(dados_p.read_text(encoding="utf-8"))
        nome, bruto, caminho = (recomendacao if a.modo == "recomendacao" else resultado)(dados)
    except (DadosInvalidos, OSError, ValueError, pg.Recusa) as exc:
        print("RECUSADO: " + (exc.codigo if isinstance(exc, pg.Recusa) else str(exc)[:120]), file=sys.stderr)
        return 1
    saida_p.write_bytes(bruto)
    print("NOME=" + nome)
    print("EVENTO=" + caminho)
    return 0


if __name__ == "__main__":
    sys.exit(main())
