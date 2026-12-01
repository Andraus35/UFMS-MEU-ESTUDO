"""Plano declarado do PEND-01 (E91): formato fechado do arquivo de plano e leitor, com o horário vindo do COMMIT, não do proponente.

Biblioteca OFFLINE e fail-closed. O plano é o arquivo `comandos/planos/<nome>.json` do `entrada`: declara, ANTES do comando, quais chaves de idempotência,
operações e destinos o agente vai usar (padrão plan-then-execute, E99). O chamador (o runner) injeta o horário do commit do plano e o do comando; aqui
nada lê relógio, arquivo, rede nem credencial.

Formato (campos fechados, sem repetição, sem texto livre):
  {"schema_version": "...", "run_id": str, "chaves": [idempotency_key...], "operacoes": [...], "destinos": [...],
   "start": {"sha_contrato": 40 hex, "recibo": {"sha": 40 hex, "hashes": {arquivo: 64 hex}}}}  (o recibo do START que o agente leu)
  · `operacoes` só da tabela da caixa (sem `registrar_*`) e `destinos` EXATAMENTE os designados pelo esquema para essas operações;
  · `chaves` são as chaves de idempotência dos comandos que o plano cobre (de 1 a 20): o comando fora da lista é recusado (action-selector).

Limites: o horário injetado prova que o plano veio ANTES DO COMANDO, não antes da leitura de dado externo (regra de processo, não verificável aqui); e vale
SÓ se a FONTE do horário não for controlada por quem propõe: a data de um commit git é escolhida por quem commita (pode ser antedatada), então só o
horário que o SERVIDOR define (commit pela API do GitHub, ou a primeira observação do runner) é prova; a biblioteca não prova que o runner use o resultado.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone

try:
    import agent_commands
    import command_box
except ModuleNotFoundError:  # pragma: no cover - uso como pacote
    from scripts import agent_commands, command_box

MAX_BYTES = 8192
MAX_CHAVES = 20
CAMPOS = {"schema_version", "run_id", "chaves", "operacoes", "destinos", "start"}
_HEX40, _HEX64 = re.compile(r"^[0-9a-f]{40}$"), re.compile(r"^[0-9a-f]{64}$")
_RUN = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


class PlanoInvalido(ValueError):
    """Levanta só o CÓDIGO do motivo (nunca o conteúdo)."""


def _sem_repeticao(pares):
    visto = {}
    for k, v in pares:
        if k in visto:
            raise ValueError("chave repetida")
        visto[k] = v
    return visto


def _hora(texto) -> datetime:
    if not isinstance(texto, str):
        raise PlanoInvalido("HORARIO_INVALIDO")
    try:
        t = datetime.fromisoformat(texto.replace("Z", "+00:00"))
    except ValueError:
        raise PlanoInvalido("HORARIO_INVALIDO") from None
    if t.tzinfo is None:
        raise PlanoInvalido("HORARIO_INVALIDO")
    return t.astimezone(timezone.utc)


def _lista_de_textos(valor, codigo, maximo=None):
    if not (isinstance(valor, list) and valor and all(isinstance(x, str) and x for x in valor)) or len(set(valor)) != len(valor):
        raise PlanoInvalido(codigo)
    if maximo is not None and len(valor) > maximo:
        raise PlanoInvalido(codigo)
    return valor


def ler_plano(raw, commit_do_plano: str) -> dict:
    """Valida os bytes do plano e devolve o plano no formato de `gates_entrada` (`declarado_em` = horário do COMMIT). Levanta PlanoInvalido(codigo)."""
    if not isinstance(raw, (bytes, bytearray)):
        raise PlanoInvalido("PLANO_TIPO")
    if len(raw) > MAX_BYTES:
        raise PlanoInvalido("PLANO_GRANDE")
    try:
        d = json.loads(bytes(raw).decode("utf-8"), object_pairs_hook=_sem_repeticao)
    except (UnicodeDecodeError, ValueError, RecursionError):
        raise PlanoInvalido("PLANO_ILEGIVEL") from None
    if not isinstance(d, dict) or set(d) != CAMPOS:
        raise PlanoInvalido("PLANO_CAMPOS")
    schema = agent_commands.load_schema()
    if d["schema_version"] != schema["schema_version"] or isinstance(d["schema_version"], bool):
        raise PlanoInvalido("PLANO_VERSAO")
    if not (isinstance(d["run_id"], str) and _RUN.fullmatch(d["run_id"])):
        raise PlanoInvalido("PLANO_RUN")
    chaves = _lista_de_textos(d["chaves"], "PLANO_CHAVES", MAX_CHAVES)
    padrao = re.compile(schema["limits"]["idempotency_key_pattern"])
    if not all(padrao.fullmatch(c) for c in chaves):
        raise PlanoInvalido("PLANO_CHAVES")
    operacoes = _lista_de_textos(d["operacoes"], "PLANO_OPERACOES")
    permitidas = set().union(*command_box.box_operations().values())
    if any(o not in permitidas for o in operacoes):  # só o que a caixa promove: nunca registrar_*
        raise PlanoInvalido("PLANO_OPERACAO_FORA_DA_CAIXA")
    destinos = _lista_de_textos(d["destinos"], "PLANO_DESTINOS")
    if set(destinos) != {schema["destinations"][o] for o in operacoes}:  # exatamente os designados, nem a mais nem a menos
        raise PlanoInvalido("PLANO_DESTINOS_INCOERENTES")
    start = d["start"]
    if not (isinstance(start, dict) and set(start) == {"sha_contrato", "recibo"} and isinstance(start["sha_contrato"], str) and _HEX40.fullmatch(start["sha_contrato"])
            and isinstance(start["recibo"], dict) and set(start["recibo"]) == {"sha", "hashes"} and isinstance(start["recibo"]["sha"], str)
            and _HEX40.fullmatch(start["recibo"]["sha"]) and isinstance(start["recibo"]["hashes"], dict) and 1 <= len(start["recibo"]["hashes"]) <= 12
            and all(isinstance(k, str) and 0 < len(k) <= 120 and isinstance(v, str) and _HEX64.fullmatch(v) for k, v in start["recibo"]["hashes"].items())):
        raise PlanoInvalido("PLANO_START")
    return {"operacoes": operacoes, "destinos": destinos, "chaves": chaves, "run_id": d["run_id"], "start": start, "declarado_em": _hora(commit_do_plano).isoformat()}


def plano_antes_do_comando(commit_do_plano: str, commit_do_comando: str) -> None:
    """O plano tem de ter sido commitado ANTES do comando (instantes iguais não valem: não há prova de ordem). Levanta PlanoInvalido."""
    if not _hora(commit_do_plano) < _hora(commit_do_comando):
        raise PlanoInvalido("PLANO_NAO_ANTECEDE_O_COMANDO")


def leituras_comprovadas(commit_do_comando: str) -> list:
    """O que o runner consegue PROVAR: o comando existe desde o seu commit. Não prova quando o dado externo foi lido (ver limites)."""
    return [_hora(commit_do_comando).isoformat()]
