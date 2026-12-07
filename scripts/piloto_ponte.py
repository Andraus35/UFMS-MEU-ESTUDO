#!/usr/bin/env python3
"""Gate da PONTE EFETIVA do piloto (06/12/2026, pedido do proprietario): a Zapia no fluxo, intermediando o estudante, os agentes e as plataformas. Offline, somente leitura.

O piloto so conta como "ciclo funciona" se cada elo abaixo tiver EVIDENCIA conferida por codigo nos artefatos do `entrada` e se a Zapia estiver NO CAMINHO de cada um:
  GEMINI  Tutor -> caixa de comandos -> Zapia (N1X) -> Gemini Notebook -> conferencia: registro N1X `PRONTO_PARA_O_TUTOR`, sem parados nem pendentes, todo item CONFERIDA,
          comando integro, e a resposta da Zapia (`comandos/respostas/<item>`) com o MESMO sha256 do registro;
  TEC     agente -> Zapia -> TEC Concursos (so leitura): pedido `tec_*` do orquestrador, resposta da Zapia ACEITA pelo canal (eco do pedido, formato, sem dado pessoal) e, se a
          operacao esta no catalogo fechado, eco da versao do procedimento;
  IDA     agente -> Zapia -> estudante: recibo de volta em `comandos/entregas/` conferido contra o recibo da promocao (mesmo hash, ENTREGUE, origem tutor ou coach);
  VOLTA   estudante -> Zapia -> fila `entrada` -> portao -> privado: so vale quando CADA entrega (`ent-NNNN`) foi ACEITA por `canal_entrega.conferir` (o dono grava a entrada e o
          pedido; a Zapia copia para a fila e responde com eco) E o readback do privado foi conferido. Sem entregas pelo canal ENTR e GAP: o `zapia token` faz o papel dela.
Veredito: PONTE_EFETIVA (todos PASS), PONTE_EFETIVA_COM_RESSALVAS (sem GAP, mas com autorrelato da Zapia ressalvado, confianca B) ou PONTE_FALHA (qualquer GAP). Nada disto afirma que o CODIGO da Zapia rodou:
o que se confere e o artefato que so existe se ela executou (eco, hash, recibo), e o autorrelato dela segue confianca B.
Uso: python scripts/piloto_ponte.py --entrada ~/ufms-meu-estudo-entrada --manifesto ~/piloto/ponte.json
Manifesto: {"gemini":{"prefixo":"n1w"},"tec":{"pedido":"eng-0036"},"ida":{"entrega":"<nome>.json"},"volta":{"eventos_promovidos":2,"readback":true,"entregas":["ent-0001"]}}
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import canal_engenharia as ce  # noqa: E402
import canal_entrega as ce_entrega  # noqa: E402
import catalogo_zapia as cz  # noqa: E402
import zapia_entrega as ze  # noqa: E402

ELOS = ("GEMINI", "TEC", "IDA", "VOLTA")
PASS, RESSALVA, GAP = "PASS", "PASS_COM_RESSALVA", "GAP"
BASE = Path("comandos") / "engenharia"


def _json(caminho: Path):
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _seguro(texto) -> bool:
    return isinstance(texto, str) and 0 < len(texto) <= 64 and all(c.isalnum() or c in "-_." for c in texto) and ".." not in texto


def elo_gemini(raiz: Path, ev) -> dict:
    prefixo = ev.get("prefixo") if isinstance(ev, dict) else None
    if not _seguro(prefixo):
        return {"estado": GAP, "motivo": "prefixo ausente ou invalido"}
    reg = _json(raiz / BASE / "n1x" / prefixo / "registro.json")
    if not isinstance(reg, dict):
        return {"estado": GAP, "motivo": "registro N1X ausente"}
    itens = reg.get("itens")
    if reg.get("veredito") != "PRONTO_PARA_O_TUTOR" or reg.get("parados") != 0 or reg.get("pendentes") != 0 or not isinstance(itens, dict) or not itens:
        return {"estado": GAP, "motivo": "veredito, parados ou pendentes fora do exigido"}
    for nome, it in sorted(itens.items()):
        if not isinstance(it, dict) or it.get("estado") != "CONFERIDA" or it.get("comando_integro") is not True or it.get("codigos_gates") or not _seguro(it.get("pedido_eng")) or not _seguro(nome):
            return {"estado": GAP, "motivo": f"item {nome} nao conferido"}
        resposta = raiz / "comandos" / "respostas" / nome  # a resposta do N1X mora em comandos/respostas/<item> (canal_n1x)
        if not resposta.is_file() or hashlib.sha256(resposta.read_bytes()).hexdigest() != it.get("resposta_sha256"):
            return {"estado": GAP, "motivo": f"resposta da Zapia de {nome} ausente ou com hash diferente do registro"}
    return {"estado": RESSALVA if reg.get("ressalvas") else PASS, "motivo": "registro conferido e respostas da Zapia com o hash do registro", "ressalvas": list(reg.get("ressalvas") or [])}


def elo_tec(raiz: Path, ev) -> dict:
    pedido_id = ev.get("pedido") if isinstance(ev, dict) else None
    if not _seguro(pedido_id):
        return {"estado": GAP, "motivo": "pedido ausente ou invalido"}
    pedido = _json(raiz / BASE / "pedidos" / f"{pedido_id}.json")
    resposta = _json(raiz / BASE / "respostas" / f"{pedido_id}.json")
    if not isinstance(pedido, dict) or not isinstance(resposta, dict):
        return {"estado": GAP, "motivo": "pedido ou resposta ausente"}
    if pedido.get("origem") != "orquestrador" or not str(pedido.get("operacao", "")).startswith("tec_"):
        return {"estado": GAP, "motivo": "o pedido nao e uma operacao tec_* do orquestrador"}
    veredito = ce.conferir(raiz, pedido_id)
    if veredito.get("veredito") != "ACEITA" or veredito.get("estado_da_resposta") != "RESPONDIDO":
        return {"estado": GAP, "motivo": "o canal nao aceitou a resposta (" + str(veredito.get("codigo")) + ")"}
    if pedido["operacao"] in cz.LISTA_FIXA:
        itens = resposta.get("itens") or resposta.get("items") or []
        if not itens or not cz.conferir_eco(pedido["operacao"], itens[0].get("valor"), ROOT):
            return {"estado": GAP, "motivo": "eco da versao do procedimento do catalogo nao confere"}
    return {"estado": RESSALVA, "motivo": "resposta aceita pelo canal com eco do pedido (autorrelato B: a leitura da tela nao e conferida por codigo)"}


def elo_ida(raiz: Path, ev) -> dict:
    nome = ev.get("entrega") if isinstance(ev, dict) else None
    if not _seguro(nome):
        return {"estado": GAP, "motivo": "entrega ausente ou invalida"}
    entrega = raiz / "comandos" / "entregas" / nome
    if not entrega.is_file():
        return {"estado": GAP, "motivo": "recibo de volta ausente"}
    recibos = {}
    for c in sorted((raiz / "comandos" / "recibos").glob("*.json")):
        r = _json(c)
        if isinstance(r, dict) and isinstance(r.get("hash_corpo"), str):
            recibos[c.name] = r["hash_corpo"]
    codigo = ze.conferir_entrega(entrega.read_bytes(), recibos, nome)
    if codigo:
        return {"estado": GAP, "motivo": "recibo de volta nao confere (" + codigo + ")"}
    return {"estado": PASS, "motivo": "recibo de volta com o hash do recibo da promocao"}


def elo_volta(raiz: Path, ev) -> dict:
    """A volta so e PASS_COM_RESSALVA quando CADA entrega foi conferida pelo canal ENTR (`canal_entrega.conferir` ACEITA: pedido do dono, copia da Zapia com o mesmo blob sha e eco)."""
    if not isinstance(ev, dict) or set(ev) != {"eventos_promovidos", "readback", "entregas"}:
        return {"estado": GAP, "motivo": "evidencia da volta ausente ou fora do formato"}
    if type(ev["eventos_promovidos"]) is not int or ev["eventos_promovidos"] < 2 or ev["readback"] is not True:
        return {"estado": GAP, "motivo": "menos de 2 eventos promovidos ou sem readback do privado"}
    entregas = ev["entregas"]
    if not isinstance(entregas, list) or not entregas or len(set(entregas)) != len(entregas) or not all(isinstance(i, str) and ce_entrega.ID.fullmatch(i) for i in entregas):
        return {"estado": GAP, "motivo": "ZAPIA_NAO_ENTREGOU_O_RESULTADO: sem entregas ent-NNNN pelo canal ENTR (o zapia token nao conta como a Zapia)"}
    for i in entregas:
        r = ce_entrega.conferir(raiz, i)
        if r["veredito"] != "ACEITA":
            return {"estado": GAP, "motivo": f"entrega {i} nao aceita pelo canal ENTR ({r['codigo']})"}
    return {"estado": RESSALVA, "motivo": "entrega copiada pela Zapia e conferida pelo canal ENTR (blob sha e eco do pedido); a copia ser dela e autorrelato B e o readback do privado e relato dele"}


FUNCOES = {"GEMINI": ("gemini", elo_gemini), "TEC": ("tec", elo_tec), "IDA": ("ida", elo_ida), "VOLTA": ("volta", elo_volta)}


def avaliar(raiz, manifesto) -> dict:
    raiz = Path(raiz)
    if not isinstance(manifesto, dict) or set(manifesto) - {"gemini", "tec", "ida", "volta"}:
        return {"veredito": "PONTE_FALHA", "elos": {e: {"estado": GAP, "motivo": "manifesto fora do formato"} for e in ELOS}}
    elos = {}
    for elo in ELOS:
        chave, fn = FUNCOES[elo]
        elos[elo] = fn(raiz, manifesto.get(chave))
    estados = [e["estado"] for e in elos.values()]
    veredito = "PONTE_FALHA" if GAP in estados else ("PONTE_EFETIVA_COM_RESSALVAS" if RESSALVA in estados else "PONTE_EFETIVA")
    return {"veredito": veredito, "elos": elos}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--entrada", required=True)
    ap.add_argument("--manifesto", required=True)
    a = ap.parse_args(argv)
    try:
        manifesto = json.loads(Path(a.manifesto).expanduser().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        print("RECUSADO: manifesto ilegivel", file=sys.stderr)
        return 1
    r = avaliar(Path(a.entrada).expanduser(), manifesto)
    for elo, v in r["elos"].items():
        print(f"{elo:7} {v['estado']:18} {v['motivo']}")
    print("VEREDITO:", r["veredito"])
    return 0 if r["veredito"] in ("PONTE_EFETIVA", "PONTE_EFETIVA_COM_RESSALVAS") else 2


if __name__ == "__main__":
    sys.exit(main())
