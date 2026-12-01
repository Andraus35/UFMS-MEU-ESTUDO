"""WIP (01/12/2026): SEM TESTES e NÃO USAR em produção; ver as pendências abaixo e em memory/PENDENCIAS_ABERTAS.md.
Pendências deste módulo: (1) testes com `Operacoes` falsa; (2) backfill de `execucoes.json` das rodadas n1f a n1j (horários das issues do GitHub), sem o que o decisor para por histórico sem horário; (3) identidade do prompt para o G4: o `hash_corpo` DIFERE entre n1h, n1i e n1j (o nome do comando entra no corpo), então é preciso agrupar pelo arquivo de propostas e pelo tipo, não pelo hash; (4) `Operacoes` real (git e gh).

PTE-06 (PP-05): CHAMADOR do orquestrador da amostra da ponte. Automatiza os passos que o orquestrador fez à mão na rodada n1j, com as guardas em CÓDIGO.

Passos de uma execução: (1) ler o histórico gravado no `entrada`; (2) o decisor (`ponte_amostra_guardas.decidir`) escolhe a ação com os limites APROVADOS por ele
(`config/ponte_amostra_limites.json`); (3) se for EXECUTAR: prepara o kit offline, grava SÓ o comando escolhido em `comandos/validados/` e `comandos/recibos/`, abre a
issue `N1X <nome> <eng-id>`, espera `RESP <eng-id>`, confere por código (`canal_n1x.conferir_rodada`) e persiste meta, ids, registro e horários.
Todo efeito externo (git, GitHub, espera) entra INJETADO por `Operacoes`; nada aqui tem credencial. Sem limites aprovados o decisor manda PARAR e nada é gravado.

Limites (honestos): o horário `em` vem da issue criada (relógio do GitHub, lido pelo orquestrador), não da Zapia; isto NÃO é autenticação (quem escreve no `entrada` pode
forjar arquivos: integridade por hash do comando, não autenticidade); ainda precisa de uma sessão do orquestrador viva a cada passo; autorrelato da Zapia (B)."""
from __future__ import annotations

import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

try:
    import canal_n1x
    import ponte_amostra_guardas as guardas
except ModuleNotFoundError:  # uso como pacote
    from scripts import canal_n1x, ponte_amostra_guardas as guardas

ROOT = Path(__file__).resolve().parents[1]
N1X = Path("comandos/engenharia/n1x")
LIMITES = Path("config/ponte_amostra_limites.json")
_NOME = re.compile(r"^(n1[a-z0-9]{1,3})-(fonte|contraprova|questao)$")
LETRAS = "abcdefghijklmnopqrstuvwxyz"


class ChamadorErro(RuntimeError):
    pass


def _json(caminho: Path):
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def carregar_limites(root: Path = ROOT):
    """Limites aprovados ou None (o decisor então manda PARAR)."""
    return _json(Path(root) / LIMITES)


def ler_execucoes(entrada) -> list:
    """Histórico no formato do decisor, de `comandos/engenharia/n1x/<rodada>/{registro,ids,execucoes}.json`. Item sem horário fica sem `em` (o decisor para)."""
    saida, base = [], Path(entrada) / N1X
    for pasta in sorted(p for p in (base.iterdir() if base.is_dir() else []) if p.is_dir()):
        registro, tempos = _json(pasta / "registro.json"), _json(pasta / "execucoes.json") or {}
        if not isinstance(registro, dict):
            continue
        for nome, item in (registro.get("itens") or {}).items():
            chave = nome.removesuffix(".json")
            m = _NOME.match(chave)
            marca = tempos.get(chave) or {}
            saida.append({"prompt": m.group(2) if m else None, "comando": chave, "estado": item.get("estado"), "codigo_parada": item.get("codigo_parada"),
                          "codigos_gates": item.get("codigos_gates") or [], "codigos_finos": item.get("codigos_finos") or [], "conferencia": item.get("conferencia"),
                          "pedido_eng": item.get("pedido_eng"), "em": marca.get("em")})
    return saida


def proximo_prefixo(entrada) -> str:
    """Primeiro prefixo `n1x` livre depois dos existentes (n1k, n1l, ...). Levanta se não houver."""
    usados = set()
    for pasta in (Path(entrada) / N1X).glob("n1*"):
        usados.add(pasta.name)
    validados = Path(entrada) / "comandos" / "validados"
    for p in (validados.glob("n1*-*.json") if validados.is_dir() else []):
        usados.add(p.name.split("-", 1)[0])
    for a in LETRAS:
        if (cand := "n1" + a) not in usados:
            return cand
    raise ChamadorErro("sem prefixo livre de uma letra")


def decidir_proxima(entrada, agora, *, root: Path = ROOT, parada_manual: bool = False) -> dict:
    """Ação do decisor com os limites do repositório (ausentes: PARAR) e os ids já usados no `entrada`."""
    return guardas.decidir(ler_execucoes(entrada), carregar_limites(root), agora, parada_manual=parada_manual)


def meta_reduzida(meta: dict, nome: str) -> dict:
    """Meta do kit só com o comando escolhido: a rodada de um comando confere sem apontar os outros dois como pendentes."""
    if nome not in meta.get("itens", {}):
        raise ChamadorErro("comando fora do kit")
    out = {k: v for k, v in meta.items() if k != "itens"}
    out["itens"] = {nome: meta["itens"][nome]}
    return out


class Operacoes:
    """Efeitos externos injetados. A implementação real usa git e gh; os testes usam um falso."""

    def preparar_kit(self, prefixo: str, saida: Path) -> None: ...
    def publicar(self, entrada: Path, caminhos: list, mensagem: str) -> None: ...
    def abrir_issue(self, titulo: str) -> str: ...  # devolve created_at
    def esperar_resposta(self, eng_id: str) -> "str | None": ...  # devolve created_at da issue `RESP <eng-id>` ou None (tempo esgotado)
    def sincronizar(self, entrada: Path) -> None: ...  # traz o que a Zapia gravou


def executar(entrada, acao: dict, ops: Operacoes, *, kit_dir: Path, root: Path = ROOT) -> dict:
    """Executa UMA ordem EXECUTAR do decisor. Recusa qualquer outra ação, destino que já existe e sobrescrita. Devolve o resumo do que foi gravado e conferido."""
    if not isinstance(acao, dict) or acao.get("acao") != "EXECUTAR":
        raise ChamadorErro("só a ação EXECUTAR do decisor executa")
    prompt, eng_id = acao.get("prompt"), acao.get("eng_id")
    if prompt not in guardas.PROMPTS or not (isinstance(eng_id, str) and canal_n1x.ID_N1X.fullmatch(eng_id)):
        raise ChamadorErro("ação malformada")
    entrada, kit_dir = Path(entrada), Path(kit_dir)
    prefixo = proximo_prefixo(entrada)
    nome = f"{prefixo}-{prompt}"
    arquivo = nome + ".json"
    ops.preparar_kit(prefixo, kit_dir)
    meta = _json(kit_dir / "meta.json")
    if not isinstance(meta, dict):
        raise ChamadorErro("kit sem meta.json")
    alvos = {f"comandos/validados/{arquivo}": kit_dir / arquivo, f"comandos/recibos/{arquivo}": kit_dir / (nome + ".recibo.json"),
             f"{N1X}/{prefixo}/meta.json": None, f"{N1X}/{prefixo}/ids.json": None}
    for rel in alvos:
        if (entrada / rel).exists():
            raise ChamadorErro(f"já existe: {rel}")
    (entrada / N1X / prefixo).mkdir(parents=True, exist_ok=True)
    for rel, origem in alvos.items():
        if origem is not None:
            (entrada / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(origem, entrada / rel)
    (entrada / N1X / prefixo / "meta.json").write_text(json.dumps(meta_reduzida(meta, arquivo), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (entrada / N1X / prefixo / "ids.json").write_text(json.dumps({nome: eng_id}, indent=2) + "\n", encoding="utf-8")
    ops.publicar(entrada, list(alvos), f"N1: comando sintetico da amostra da ponte ({nome}, {eng_id}; sem dado pessoal)")
    em = ops.abrir_issue(canal_n1x.campainha(nome, eng_id))
    resposta_em = ops.esperar_resposta(eng_id)
    tempos = {nome: {"em": em, "resposta_em": resposta_em, "origem": "issues_do_github"}}
    (entrada / N1X / prefixo / "execucoes.json").write_text(json.dumps(tempos, indent=2) + "\n", encoding="utf-8")
    if resposta_em is None:
        (entrada / N1X / prefixo / "registro.json").write_text(json.dumps({"itens": {arquivo: {"estado": "PENDENTE", "pedido_eng": eng_id}}}, indent=2) + "\n", encoding="utf-8")
        ops.publicar(entrada, [f"{N1X}/{prefixo}/execucoes.json", f"{N1X}/{prefixo}/registro.json"], f"N1X {prefixo}: sem resposta no tempo (pendente)")
        return {"prefixo": prefixo, "nome": nome, "eng_id": eng_id, "estado": "PENDENTE", "em": em}
    ops.sincronizar(entrada)
    rel = canal_n1x.conferir_rodada(entrada, prefixo)
    (entrada / N1X / prefixo / "registro.json").write_text(json.dumps(rel, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    ops.publicar(entrada, [f"{N1X}/{prefixo}/execucoes.json", f"{N1X}/{prefixo}/registro.json"], f"N1X {prefixo}: registro da execucao ({nome}; conferido por codigo)")
    item = rel["itens"].get(arquivo, {})
    return {"prefixo": prefixo, "nome": nome, "eng_id": eng_id, "estado": item.get("estado"), "codigo_parada": item.get("codigo_parada"),
            "conferencia": item.get("conferencia"), "em": em, "resposta_em": resposta_em, "veredito": rel["veredito"]}


def agora_utc() -> datetime:
    return datetime.now(timezone.utc)
