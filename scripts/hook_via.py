#!/usr/bin/env python3
"""HOOK-VIA: CHAMADOR do orquestrador da via de atualização de hooks (05/12/2026). Um ciclo completo, por código, no mesmo canal:
(1) gera o texto do hook por código e confere que cabe; (2) grava `comandos/engenharia/hooks/<nome>.txt` e o pedido `pedidos/<id>.json` no `entrada` e publica (leitura de volta do commit);
(3) abre a campainha `HOOK eng-NNNN`; (4) espera `RESP <id>`; (5) traz a resposta, RECONFERE o arquivo de texto (não foi alterado) e confere a resposta (`canal_hook.validar_resposta`);
(6) grava `registro/<id>.json` com veredito e publica. Todo efeito externo entra INJETADO por `Operacoes` (as mesmas do chamador da ponte); sem credencial aqui.
Sem `--efetivar` só imprime o plano. LIMITES: autorrelato da Zapia (B); a primeira colagem (criar o hook HOOK) é manual e única; o veredito prova que o relato bate, não a configuração interna."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import canal_engenharia as ce  # noqa: E402
import canal_hook as ch  # noqa: E402
from ponte_chamador import ChamadorErro, Operacoes, OperacoesReais  # noqa: E402


def proximo_id(entrada) -> str:
    """Primeiro id eng-NNNN livre acima de todos os já usados em pedidos/, respostas/ e registro/ (nunca reaproveita)."""
    base = Path(entrada) / ce.BASE
    usados = [int(p.stem.split("-")[1]) for pasta in ("pedidos", "respostas", "registro") for p in (base / pasta).glob("eng-[0-9][0-9][0-9][0-9].json")]
    n = (max(usados) if usados else 0) + 1
    if n > 8999:  # eng-9000 a 9999 são da ponte N1X
        raise ChamadorErro("faixa eng-0001 a eng-8999 esgotada")
    return f"eng-{n:04d}"


def plano(entrada, nome: str, motivo: str, config: Path = ch.CONFIG) -> dict:
    id_ = proximo_id(entrada)
    pedido = ch.montar_pedido(id_, nome, motivo, config)
    return {"id": id_, "hook": nome, "hook_id": pedido["params"]["hook_id"], "caracteres": pedido["params"]["caracteres"], "campainha": ch.campainha(id_), "pedido": pedido}


def executar(entrada, nome: str, motivo: str, ops: Operacoes, config: Path = ch.CONFIG) -> dict:
    base = Path(entrada) / ce.BASE
    ops.sincronizar(Path(entrada))
    if (base / "PARAR").exists():
        return {"veredito": "PARADA_ATIVA", "codigo": "PARAR"}
    p = plano(entrada, nome, motivo, config)
    id_, pedido = p["id"], p["pedido"]
    texto = ch.texto_do_hook(nome)
    (base / "hooks").mkdir(parents=True, exist_ok=True)
    (base / "pedidos").mkdir(parents=True, exist_ok=True)
    arq_texto = base / "hooks" / f"{nome}.txt"
    arq_texto.write_text(texto, encoding="utf-8", newline="")
    arq_pedido = base / "pedidos" / f"{id_}.json"
    arq_pedido.write_text(json.dumps(pedido, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    ops.publicar(Path(entrada), [str(arq_texto.relative_to(entrada)), str(arq_pedido.relative_to(entrada))], f"HOOK {id_}: texto do hook {nome} e pedido")
    ops.abrir_issue(ch.campainha(id_))
    if ops.esperar_resposta(id_) is None:
        return {"id": id_, "veredito": "SEM_RESPOSTA", "codigo": "TEMPO_ESGOTADO"}
    ops.sincronizar(Path(entrada))
    if arq_texto.read_text(encoding="utf-8") != texto:  # o arquivo que a Zapia leu pode ter sido trocado depois do envio
        reg = {"id": id_, "veredito": "RECUSADA", "codigo": "TEXTO_ALTERADO_NO_REPOSITORIO"}
    else:
        reg = ch.conferir_hook(Path(entrada), id_, config)
    reg["hook"] = nome
    reg["hook_id"] = pedido["params"]["hook_id"]
    arq_reg = base / "registro" / f"{id_}.json"
    arq_reg.parent.mkdir(parents=True, exist_ok=True)
    arq_reg.write_text(json.dumps(reg, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    ops.publicar(Path(entrada), [str(arq_reg.relative_to(entrada))], f"HOOK {id_}: registro ({reg['veredito']})")
    return reg


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Via do canal para atualizar um hook da Zapia (só imprime o plano sem --efetivar).")
    ap.add_argument("--entrada", required=True)
    ap.add_argument("--hook", required=True, choices=ch.NOMES)
    ap.add_argument("--motivo", default="atualizacao do texto do hook por codigo")
    ap.add_argument("--efetivar", action="store_true")
    a = ap.parse_args(argv)
    try:
        if not a.efetivar:
            p = plano(a.entrada, a.hook, a.motivo)
            print(json.dumps({k: p[k] for k in ("id", "hook", "hook_id", "caracteres", "campainha")}, indent=1, ensure_ascii=False))
            print("simulacao: nada foi gravado nem enviado (use --efetivar)")
            return 0
        r = executar(a.entrada, a.hook, a.motivo, OperacoesReais(ROOT))
    except (ValueError, ChamadorErro) as exc:
        print("FALHA: " + str(exc), file=sys.stderr)
        return 2
    print(json.dumps(r, indent=1, ensure_ascii=False))
    return 0 if r.get("veredito") == "ACEITA" else 1


if __name__ == "__main__":
    sys.exit(main())
