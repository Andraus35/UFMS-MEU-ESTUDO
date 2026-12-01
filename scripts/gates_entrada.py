"""Ponto de entrada dos gates (PEND-01, E91): liga uma PROPOSTA de Tutor ou Coach ao efeito externo SÓ por capacidade assinada.

Biblioteca OFFLINE e fail-closed; não altera `tool_gateway`, `gateway_filter`, `source_gate`, `fact_gate` nem `safe_renderer` (SHA pinado do GQ-D):
só os CHAMA. Práticas (E99): (1) autorização fora do modelo, por capacidade assinada, de curta duração e ligada a ator, ferramenta,
destino, parâmetros e plano; (2) PLANO declarado ANTES de qualquer leitura de dado externo, e chamada fora do plano é recusada;
(3) o texto externo entra só como dado (a proposta não carrega instrução executável: só campos fechados); (4) as chaves ficam no
`Corretor`, fora do modelo (aqui só há chaves sintéticas passadas pelo chamador).

UMA FONTE DA VERDADE: a proposta carrega o COMANDO da caixa (`comando.raw`, os mesmos bytes que `command_box.validar` e o runner veem); ator,
operação, destino, parâmetros e chave de idempotência (`event_id`) são DERIVADOS dele, nunca repetidos fora dele, para que o que se
valida seja exatamente o que se executa.

Etapas, em ordem fixa; a primeira que falhar PARA e devolve só um CÓDIGO (nunca o conteúdo), com `efeito_externo` falso:
  1 forma e tamanho (65.536 bytes UTF-8) e comando legível · 2 plano (declarado antes das leituras externas; operação e destino dentro do plano) ·
  3 verificadores (padrão: entrega `delivery_gate` com recibo do START, fontes `source_gate`, fatos `fact_gate`, caixa `command_box.validar`;
  cada um devolve `None` ou um código) · 4 capacidade emitida pelo Corretor · 5 filtro de conteúdo sensível e `ToolGateway.execute`
  (allowlist, política, estado, época, assinatura, nonce, taxa) → adaptador.

Limites: o plano e as leituras externas são AUTODECLARADOS pelo proponente (a biblioteca confia no horário informado: a prova do horário, por exemplo o
commit do plano no `entrada`, é do chamador); o gateway e o ledger da caixa DEVEM ser injetados e duráveis em produção (o padrão é por chamada);
afirmação não declarada como alegação estruturada não é conferida; não prova que um agente real passe por aqui (só quem chama este módulo é contido); a "aprovação" do Corretor é a do PLANO
declarado, não humana por mensagem; o filtro é heurístico; não impede que o Tutor escreva texto falso dentro do que o plano permite
(isso é dos verificadores); o efeito é o do adaptador injetado (a Zapia, depois da promoção, está fora do alcance).
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone

try:
    import command_box
    import delivery_gate
    import fact_gate
    import gateway_filter
    import source_gate
    import tool_gateway
except ModuleNotFoundError:  # pragma: no cover - uso como pacote
    from scripts import command_box, delivery_gate, fact_gate, gateway_filter, source_gate, tool_gateway

MAX_PROPOSTA_BYTES = 65536
TTL_SEGUNDOS = 60
EXECUTADO, RECUSADO, REPETIDO = "EXECUTADO", "RECUSADO", "REPETIDO"
CODIGOS = ("PROPOSTA_INVALIDA", "PROPOSTA_GRANDE_DEMAIS", "PLANO_AUSENTE", "PLANO_TARDIO", "FORA_DO_PLANO", "DESTINO_FORA_DO_PLANO", "CHAVE_FORA_DO_PLANO",
           "VERIFICADOR_RECUSOU", "CAPACIDADE_NEGADA", "GATEWAY_RECUSOU")


def _canonico(valor) -> bytes:
    return json.dumps(valor, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _sha(valor) -> str:
    return hashlib.sha256(_canonico(valor)).hexdigest()


def _hora(texto) -> datetime:
    t = datetime.fromisoformat(texto.replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("sem fuso")
    return t.astimezone(timezone.utc)


def _recusa(codigo, etapa, **extra):
    return {"status": RECUSADO, "codigo": codigo, "etapa": etapa, "efeito_externo": False, **extra}


class Corretor:
    """Guarda as chaves FORA do modelo e emite a capacidade. Só emite para operação e destino do plano declarado."""

    def __init__(self, *, approval_key: bytes, gateway_key: bytes, approver_id: str = "corretor-do-plano"):
        self._approval_key, self._gateway_key, self.approver_id = approval_key, gateway_key, approver_id

    def gateway(self, operacoes, **kwargs):
        return tool_gateway.ToolGateway(gateway_key=self._gateway_key, allowlist=set(operacoes), **kwargs)

    def emitir(self, request: dict, plano: dict, agora: datetime):
        """Devolve o token ou levanta ValueError. Nunca emite fora do plano (defesa em profundidade: a etapa 2 já recusou)."""
        if request["tool"] not in plano["operacoes"] or request["recipient"] not in plano["destinos"]:
            raise ValueError("fora do plano")
        payload = {"approval_id": "plano-" + request["event_id"], "approver_id": self.approver_id, "approved": True,
                   "actor_id": request["actor_id"], "tool": request["tool"], "recipient": request["recipient"],
                   "action_hash": tool_gateway.action_hash(request), "policy_sha": request["policy_sha"],
                   "state_revision": request["state_revision"], "run_id": request["run_id"], "proposal_hash": request["proposal_hash"],
                   "source_set_sha": request["source_set_sha"], "output_kind": request["output_kind"],
                   "authorization_epoch": request["authorization_epoch"], "nonce": "n-" + request["event_id"],
                   "expires_at": (agora + timedelta(seconds=TTL_SEGUNDOS)).isoformat()}
        recibo = tool_gateway.sign_approval_receipt(payload, self._approval_key)
        return tool_gateway.issue_authorization(request, recibo, approval_key=self._approval_key, gateway_key=self._gateway_key, now=agora)


def ler_comando(proposta: dict) -> dict:
    """Comando da caixa (mesmos bytes do validador). Levanta ValueError se ilegível ou sem os campos que o fluxo precisa."""
    c = proposta.get("comando")
    if not (isinstance(c, dict) and isinstance(c.get("nome"), str) and isinstance(c.get("raw"), (bytes, bytearray))):
        raise ValueError("comando ausente")
    comando = command_box.parse_command(bytes(c["raw"]), command_box.agent_commands.load_schema())
    for campo in ("origin", "operation", "destination", "params", "idempotency_key"):
        if campo not in comando:
            raise ValueError("campo ausente")
    if not all(isinstance(comando[k], str) and comando[k] for k in ("origin", "operation", "destination", "idempotency_key")) or not isinstance(comando["params"], dict):
        raise ValueError("campo com tipo errado")
    return comando


def fontes_declaradas(proposta: dict) -> dict:
    return {"referencias": proposta.get("referencias", []), "alegacoes_criticas": proposta.get("alegacoes_criticas", [])}


def montar_request(proposta: dict, plano: dict, contexto: dict) -> dict:
    cmd = ler_comando(proposta)
    return {"event_id": cmd["idempotency_key"], "actor_id": cmd["origin"], "tool": cmd["operation"],
            "recipient": cmd["destination"], "parameters": cmd["params"], "policy_sha": _sha(plano),
            "state_revision": contexto["state_revision"], "run_id": proposta["run_id"], "proposal_hash": _sha({k: v.decode("utf-8", "replace") if isinstance(v, (bytes, bytearray)) else v for k, v in proposta["comando"].items()}),
            "source_set_sha": _sha(fontes_declaradas(proposta)), "output_kind": "COMMAND",
            "authorization_epoch": contexto["authorization_epoch"]}


def verificadores_reais(contexto: dict, root=None):
    """Os gates reais do repositório, na ordem entrega → fontes → fatos → caixa. Cada um devolve None ou um código."""
    raiz = root or source_gate.ROOT

    def entrega(proposta, ctx):
        cmd = ler_comando(proposta)
        start = proposta.get("start")
        if not (isinstance(start, dict) and "sha_contrato" in start and "recibo" in start):
            return "ENTREGA:start_ausente"
        envelope = {"tipo": "COMANDO", "papel": cmd["origin"], "sha_contrato": start["sha_contrato"], "recibo": start["recibo"], "corpo": "",
                    "alegacoes": proposta.get("alegacoes", []), "estruturado": {"operacao": cmd["operation"], "params": cmd["params"]}}
        r = delivery_gate.verificar_entrega(envelope, ctx["entrega"], "bloqueio", ctx["agora"])
        return None if r["decisao"] == delivery_gate.ACEITA else "ENTREGA:" + (r["motivos"][0] if r["motivos"] else r["decisao"])

    def fontes(proposta, ctx):
        for ref in proposta.get("referencias", []):
            r = source_gate.resolve_reference(ref, root=raiz)
            if r["decision"] != "EVIDENCE_RESOLVED":
                return "FONTE:" + r["reason_code"]
        return None

    def fatos(proposta, ctx):
        for alegacao in proposta.get("alegacoes_criticas", []):
            r = fact_gate.check_critical_claim(alegacao, root=raiz)
            if r["decision"] != "FACT_MATCHED":
                return "FATO:" + r["reason_code"]
        return None

    def caixa(proposta, ctx):
        c = proposta["comando"]
        r = command_box.validar(c["nome"], bytes(c["raw"]), ctx["caixa"])
        return None if r["status"] == command_box.PROMOVER else "CAIXA:" + r["codigo"]

    return [entrega, fontes, fatos, caixa]


def decidir(proposta, contexto, corretor: Corretor, adaptador, *, verificadores=None, gateway=None):
    """Decide e, só se tudo passar, executa `adaptador(parametros)` UMA vez. Nunca levanta por causa da proposta."""
    try:
        return _decidir(proposta, contexto, corretor, adaptador, verificadores, gateway)
    except Exception:  # defesa final: erro inesperado nunca vira efeito
        return _recusa("PROPOSTA_INVALIDA", "interno")


def _decidir(proposta, contexto, corretor, adaptador, verificadores, gateway):
    campos = ("run_id", "plano", "leituras_externas", "comando")
    if not isinstance(proposta, dict) or any(c not in proposta for c in campos):
        return _recusa("PROPOSTA_INVALIDA", "forma")
    if len(_canonico({k: v.decode("utf-8", "replace") if isinstance(v, (bytes, bytearray)) else v for k, v in proposta.items() if k != "comando"})) + (
            len(proposta["comando"].get("raw", b"")) if isinstance(proposta["comando"], dict) and isinstance(proposta["comando"].get("raw"), (bytes, bytearray)) else 0) > MAX_PROPOSTA_BYTES:
        return _recusa("PROPOSTA_GRANDE_DEMAIS", "forma")
    try:
        cmd = ler_comando(proposta)
    except ValueError:
        return _recusa("PROPOSTA_INVALIDA", "forma")
    plano = proposta["plano"]
    if not (isinstance(plano, dict) and isinstance(plano.get("operacoes"), list) and isinstance(plano.get("destinos"), list)
            and plano["operacoes"] and plano["destinos"] and isinstance(plano.get("declarado_em"), str)):
        return _recusa("PLANO_AUSENTE", "plano")
    declarado = _hora(plano["declarado_em"])
    leituras = proposta["leituras_externas"]
    if not isinstance(leituras, list) or any(_hora(t) < declarado for t in leituras):
        return _recusa("PLANO_TARDIO", "plano")
    if cmd["operation"] not in plano["operacoes"]:
        return _recusa("FORA_DO_PLANO", "plano")
    if cmd["destination"] not in plano["destinos"]:
        return _recusa("DESTINO_FORA_DO_PLANO", "plano")
    if "chaves" in plano and cmd["idempotency_key"] not in plano["chaves"]:  # plano com lista fechada de comandos (plano_declarado): o resto é recusado
        return _recusa("CHAVE_FORA_DO_PLANO", "plano")
    for verificador in (verificadores_reais(contexto) if verificadores is None else verificadores):
        codigo = verificador(proposta, contexto)
        if codigo:
            return _recusa("VERIFICADOR_RECUSOU", "verificadores", verificador_codigo=str(codigo)[:64])
    agora = contexto["agora"]
    request = montar_request(proposta, plano, contexto)
    try:
        token = corretor.emitir(request, plano, agora)
    except ValueError:
        return _recusa("CAPACIDADE_NEGADA", "capacidade")
    chamadas = []
    gw = gateway or corretor.gateway(plano["operacoes"])
    res = gateway_filter.guarded_execute(gw, request, token, current_state_revision=contexto["state_revision"], current_policy_sha=request["policy_sha"],
                                         current_authorization_epoch=contexto["authorization_epoch"], caller_identity="trusted_supervisor",
                                         adapter=lambda p: chamadas.append(p) or adaptador(p), now=agora)
    recibo = res.get("receipt", {})
    if res.get("status") == "COMMITTED" and res.get("replayed"):  # reenvio idempotente: devolve o recibo anterior, sem NOVO efeito
        return {"status": REPETIDO, "codigo": "IDEMPOTENT_REPLAY", "etapa": "gateway", "efeito_externo": False, "recibo": recibo}
    if res.get("status") == "COMMITTED":
        return {"status": EXECUTADO, "codigo": "COMMITTED", "etapa": "gateway", "efeito_externo": True, "recibo": recibo}
    return _recusa("GATEWAY_RECUSOU", "gateway", gateway_status=res.get("status"), gateway_codigos=list(recibo.get("reason_codes", [])),
                   efeito_externo=bool(recibo.get("effect_performed")))
