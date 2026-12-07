#!/usr/bin/env python3
"""N1X-PDF (E136, micro tarefa 3): preparo OFFLINE de uma rodada N1X de UM comando com fonte própria (texto extraído de uma norma oficial).

Para cada item de `config/propostas_normas_lg7.json` (prompt do Tutor, hash conferido) gera, no mesmo padrão do `zapia_n1_prep`: o comando `enviar_prompt_notebook` (passa pelo validador do
prompt e pela caixa de comandos), o recibo `SINTETICO_MANUAL`, a fonte `<prefixo>.txt` (texto extraído, UTF-8), o `meta.json` (com `fonte_nome` = `<prefixo>.txt`, como o hook novo do N1X devolve)
e o `ids.json`. Registra o SHA-256 do PDF original e do texto extraído em `fontes.json` (procedência). Sem rede, sem credencial, sem dado pessoal. Não prova que a Zapia executou.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import secrets
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import agent_commands  # noqa: E402
import canal_n1x  # noqa: E402
import command_box  # noqa: E402
import notebook_prompt_validator as npv  # noqa: E402
import zapia_entrega  # noqa: E402

PROPOSTAS = ROOT / "config" / "propostas_normas_lg7.json"
_RUIDO = re.compile(r"^\s*(?:\d{1,2}/\d{1,2}/\d{4}.*SEI/UFMS.*|https://sei\.ufms\.br/\S*.*|\d+/\d+\s*)$")


def limpar_texto(bruto: str) -> str:
    """Tira cabeçalho/rodapé de impressão do SEI (data + 'SEI/UFMS', URL do documento, contador de página) o recuo de impressão e linhas em branco repetidas. Não altera as palavras da norma."""
    linhas = [re.sub(r"[ \t]+", " ", l.strip()) for l in bruto.replace("\f", "\n").split("\n") if not _RUIDO.match(l)]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(linhas)).strip() + "\n"


def linha_unica(texto: str) -> str:
    """Uma só linha, espaço simples entre as palavras. A fonte que o Notebook aceitou em 22 rodadas (251 caracteres) era uma linha só; as com quebras de linha pararam na
    colagem (n1ab, n1ac). Só espaços mudam; nenhuma palavra da norma."""
    return re.sub(r"\s+", " ", texto).strip() + "\n"


AUTORIA_DERIVADA = "orquestrador_sobre_modelo_do_tutor"
CAMPOS_DO_MODELO = ("metodo", "exigencia_fonte", "formato_saida")


def _conferir_modelo(item: dict) -> None:
    """Falha fechada: o modelo do Tutor tem de existir, ter autoria `subagent_tutor` e os três campos iguais byte a byte aos do item."""
    try:
        m = item["modelo_do_tutor"]
        modelo = next(x for x in json.loads((ROOT / m["arquivo"]).read_text(encoding="utf-8"))["itens"] if x["nome"] == m["nome"])
        if modelo.get("autoria") != "subagent_tutor" or any(modelo["prompt"][c] != item["prompt"][c] for c in CAMPOS_DO_MODELO):
            raise ValueError
    except (KeyError, TypeError, StopIteration, OSError, ValueError):
        raise ValueError("a proposta derivada não é idêntica ao modelo do Tutor") from None


def carregar(caminho=PROPOSTAS) -> list:
    """Itens do Tutor. Falha fechada: autoria diferente de `subagent_tutor`, prompt recusado pelo validador, hash do texto que não confere ou nome fora do padrão."""
    try:
        itens = json.loads(Path(caminho).read_text(encoding="utf-8"))["itens"]
    except (OSError, ValueError, KeyError, TypeError):
        raise ValueError("propostas ausentes ou ilegíveis")
    vistos = set()
    for i in itens if isinstance(itens, list) else []:
        if not isinstance(i, dict) or i.get("autoria") not in ("subagent_tutor", AUTORIA_DERIVADA):
            raise ValueError("proposta sem autoria do Tutor")
        if i["autoria"] == AUTORIA_DERIVADA:  # texto do orquestrador: só tópico e lacuna são dele; método, exigência e formato têm de ser IDÊNTICOS ao modelo do Tutor (conferido aqui)
            _conferir_modelo(i)
        if not re.fullmatch(r"n1[a-z0-9]{1,3}-fonte\.json", str(i.get("nome"))) or i["nome"] in vistos:
            raise ValueError("nome da proposta fora do padrão ou repetido")
        vistos.add(i["nome"])
        r = npv.validar(i.get("prompt"))
        if not r.ok:
            raise ValueError("o validador recusou a proposta: " + str(r.codigo))
        if i.get("sha256_texto") != npv.hash_agrupado(r.texto):
            raise ValueError("o hash da proposta não confere com o texto")
    if not vistos:
        raise ValueError("nenhuma proposta")
    return itens


def montar(item: dict, texto_fonte: str, pdf_bytes: bytes | None, agora, primeiro_id: int) -> dict:
    """Kit de UM comando. Levanta ValueError se o validador, a caixa ou o preparo recusarem."""
    nome = item["nome"]
    prefixo = nome.split("-")[0]
    if not texto_fonte.strip() or "\x00" in texto_fonte:
        raise ValueError("fonte vazia ou com byte nulo")
    veredito, params = npv.preparar(dict(item["prompt"]))
    if not veredito.ok:
        raise ValueError("o validador do prompt recusou: " + str(veredito.codigo))
    schema = agent_commands.load_schema()
    comando = {"schema_version": schema["schema_version"], "origin": "tutor", "operation": "enviar_prompt_notebook", "destination": "notebook_estudo", "params": params,
               "idempotency_key": f"n1-{agora:%Y%m%d}-01-" + secrets.token_hex(4), "nonce": "n1-" + secrets.token_hex(10),
               "issued_at": agora.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    bruto = json.dumps(comando, ensure_ascii=False).encode("utf-8")
    r = command_box.validar(nome, bruto, {"agora": agora, "ledger": agent_commands.CommandLedger(), "dia_de_descanso": False, "atividades_pendentes": [], "chaves_do_dia": []})
    if r["status"] != command_box.PROMOVER:
        raise ValueError("a caixa recusaria o comando: " + str(r.get("codigo")))
    h = command_box.command_hash(comando)
    recibo = {"entrada_id": nome, "status": "PROMOVER", "codigo": "SINTETICO_MANUAL", "hash_corpo": h, "execucao": "manual-n1", "validador_sha": "0" * 40}
    fonte_bytes = texto_fonte.encode("utf-8")
    ids = canal_n1x.ids_da_rodada(prefixo, primeiro_id)
    return {"prefixo": prefixo, "nome": nome, "comando_bytes": bruto, "recibo_bytes": zapia_entrega._canonico(recibo), "fonte_bytes": fonte_bytes,
            "meta": {"fonte_nome": prefixo + ".txt", "fonte_descricao": item.get("descricao"), "itens": {nome: {"hash_corpo": h, "contraprova": False, "ancora_gabarito": None, "termos_secretos": list(item.get("termos_secretos") or []), "letra_gabarito": None}}},
            "ids": {nome.removesuffix(".json"): ids[prefixo + "-fonte"]},
            "fontes": {"fonte_txt_sha256": hashlib.sha256(fonte_bytes).hexdigest(), "pdf_sha256": hashlib.sha256(pdf_bytes).hexdigest() if pdf_bytes else None}}


def gravar(kit: dict, saida: Path) -> list:
    d = Path(saida) / kit["prefixo"]
    d.mkdir(parents=True, exist_ok=True)
    (d / kit["nome"]).write_bytes(kit["comando_bytes"])
    (d / (kit["nome"].removesuffix(".json") + ".recibo.json")).write_bytes(kit["recibo_bytes"])
    (d / (kit["prefixo"] + ".txt")).write_bytes(kit["fonte_bytes"])
    for nome, dado in (("meta.json", kit["meta"]), ("ids.json", kit["ids"]), ("fontes.json", kit["fontes"])):
        (d / nome).write_text(json.dumps(dado, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    return sorted(p.name for p in d.iterdir())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--nome", required=True, help="nome do comando, ex.: n1w-fonte.json")
    ap.add_argument("--texto", required=True, help="texto extraído da norma (UTF-8)")
    ap.add_argument("--pdf", help="PDF original (só para registrar o SHA-256)")
    ap.add_argument("--linha-unica", action="store_true", help="colapsa a fonte em uma só linha (sem quebras)")
    ap.add_argument("--primeiro-id", type=int, required=True, help="primeiro id eng-9NNN livre da rodada")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--propostas", default=str(PROPOSTAS))
    a = ap.parse_args(argv)
    try:
        item = next((i for i in carregar(a.propostas) if i["nome"] == a.nome), None)
        if item is None:
            raise ValueError("nome sem proposta do Tutor")
        texto = limpar_texto(Path(a.texto).read_text(encoding="utf-8"))
        texto = linha_unica(texto) if a.linha_unica else texto
        pdf = Path(a.pdf).read_bytes() if a.pdf else None
        kit = montar(item, texto, pdf, datetime.now(timezone.utc), a.primeiro_id)
        print(json.dumps({"saida": str(Path(a.saida) / kit["prefixo"]), "arquivos": gravar(kit, Path(a.saida)), "ids": kit["ids"], "fontes": kit["fontes"]}, ensure_ascii=False))
    except ValueError as exc:
        print("RECUSADO: " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
