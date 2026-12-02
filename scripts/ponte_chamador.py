"""PTE-06 (PP-05), 01/12/2026: testado com `Operacoes` falsa (tests/test_ponte_chamador.py); `OperacoesReais` (git e gh) só testada com executor falso, SEM execução real.
Identidade do prompt para o G4: SHA-256 do texto `params.prompt` do comando (o `hash_corpo` muda a cada rodada porque o nome do comando entra no corpo). Só entra na amostra a versão VIGENTE do prompt (a da rodada mais recente); rodadas de versão anterior (n1f e n1g) ficam de fora e aparecem em `rodadas_excluidas`.

PTE-06 (PP-05): CHAMADOR do orquestrador da amostra da ponte. Automatiza os passos que o orquestrador fez à mão na rodada n1j, com as guardas em CÓDIGO.

Passos de uma execução: (1) ler o histórico gravado no `entrada`; (2) o decisor (`ponte_amostra_guardas.decidir`) escolhe a ação com os limites APROVADOS por ele
(`config/ponte_amostra_limites.json`); (3) se for EXECUTAR: prepara o kit offline, grava SÓ o comando escolhido em `comandos/validados/` e `comandos/recibos/`, abre a
issue `N1X <nome> <eng-id>`, espera `RESP <eng-id>`, confere por código (`canal_n1x.conferir_rodada`) e persiste meta, ids, registro e horários.
Todo efeito externo (git, GitHub, espera) entra INJETADO por `Operacoes`; nada aqui tem credencial. Sem limites aprovados o decisor manda PARAR e nada é gravado.

Limites (honestos): o horário `em` vem da issue criada (relógio do GitHub, lido pelo orquestrador), não da Zapia; isto NÃO é autenticação (quem escreve no `entrada` pode
forjar arquivos: integridade por hash do comando, não autenticidade); ainda precisa de uma sessão do orquestrador viva a cada passo; autorrelato da Zapia (B)."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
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
APROVADOS = Path("config/ponte_prompts_aprovados.json")  # PTE-12: troca de prompt só com aprovação dele, por hash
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


def prompts_aprovados(root: Path = ROOT) -> dict:
    """PTE-12: {prompt: {"sha256", "propostas"}} da ÚLTIMA aprovação de cada tipo de prompt (arquivo ausente: nada aprovado). Arquivo malformado levanta
    ChamadorErro (falha fechada: nada executa). Uma aprovação troca o prompt vigente do tipo e REINICIA a amostra dele (itens da versão anterior saem da conta)."""
    caminho = Path(root) / APROVADOS
    if not caminho.is_file():
        return {}
    dados = _json(caminho)
    lista = dados.get("aprovados") if isinstance(dados, dict) else None
    if not isinstance(lista, list):
        raise ChamadorErro("prompts aprovados ilegíveis")
    saida = {}
    for a in lista:
        if (not isinstance(a, dict) or a.get("prompt") not in guardas.PROMPTS or not re.fullmatch(r"[0-9a-f]{64}", str(a.get("sha256"))) or a.get("aprovado_por") != "proprietario"
                or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(a.get("aprovado_em"))) or not re.fullmatch(r"config/[A-Za-z0-9_.-]+\.json", str(a.get("propostas")))):
            raise ChamadorErro("aprovação de prompt malformada")
        saida[a["prompt"]] = {"sha256": a["sha256"], "propostas": a["propostas"]}
    return saida


def _prompt_sha(entrada, comando: str):
    """SHA-256 do texto do prompt do comando validado no `entrada` (None se ilegível): é a identidade do prompt para o G4."""
    d = _json(Path(entrada) / "comandos" / "validados" / (comando + ".json"))
    prompt = ((d or {}).get("params") or {}).get("prompt") if isinstance(d, dict) else None
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest() if isinstance(prompt, str) else None


def _chave_rodada(prefixo: str):
    return (len(prefixo), prefixo)


def _historico(entrada, root: Path = ROOT):
    """(itens, vigentes): todos os itens com a identidade do prompt e o SHA da versão vigente por tipo de prompt (rodada mais recente, ou a aprovada por ele em `prompts_aprovados`)."""
    itens, base, vigentes = [], Path(entrada) / N1X, {}
    for pasta in sorted((p for p in (base.iterdir() if base.is_dir() else []) if p.is_dir()), key=lambda p: _chave_rodada(p.name)):
        registro, tempos = _json(pasta / "registro.json"), _json(pasta / "execucoes.json") or {}
        if not isinstance(registro, dict):
            continue
        for nome, item in (registro.get("itens") or {}).items():
            chave = nome.removesuffix(".json")
            m = _NOME.match(chave)
            marca = tempos.get(chave) or {}
            sha = _prompt_sha(entrada, chave)
            if m and sha:
                vigentes[m.group(2)] = sha  # a rodada mais recente por último vence
            itens.append({"prompt": m.group(2) if m else None, "comando": chave, "rodada": pasta.name, "prompt_sha256": sha, "estado": item.get("estado"),
                          "codigo_parada": item.get("codigo_parada"), "codigos_gates": item.get("codigos_gates") or [], "codigos_finos": item.get("codigos_finos") or [],
                          "conferencia": item.get("conferencia"), "pedido_eng": item.get("pedido_eng"), "em": marca.get("em")})
    for tipo, a in prompts_aprovados(root).items():
        vigentes[tipo] = a["sha256"]  # a aprovação dele vence a rodada mais recente: a versão anterior sai da amostra
    return itens, vigentes


def ler_execucoes(entrada, root: Path = ROOT) -> list:
    """Histórico no formato do decisor, só da versão VIGENTE de cada prompt. Item vigente sem horário fica sem `em` (o decisor para)."""
    itens, vigentes = _historico(entrada, root)
    return [i for i in itens if i["prompt"] is None or i["prompt_sha256"] is None or i["prompt_sha256"] == vigentes.get(i["prompt"])]


def rodadas_excluidas(entrada, root: Path = ROOT) -> list:
    """Rodadas com itens de versão anterior do prompt (fora da amostra do G4), para o relatório."""
    itens, vigentes = _historico(entrada, root)
    return sorted({i["rodada"] for i in itens if i["prompt"] and i["prompt_sha256"] and i["prompt_sha256"] != vigentes.get(i["prompt"])})


def proximo_prefixo(entrada) -> str:
    """Primeiro prefixo `n1x` livre depois dos existentes (n1k, n1l, ...). Levanta se não houver."""
    usados = set()
    for pasta in (Path(entrada) / N1X).glob("n1*"):
        usados.add(pasta.name)
    validados = Path(entrada) / "comandos" / "validados"
    for p in (validados.glob("n1*-*.json") if validados.is_dir() else []):
        usados.add(p.name.split("-", 1)[0])
    usadas = [x[2] for x in usados if re.fullmatch(r"n1[a-z]", x)]
    inicio = LETRAS.index(max(usadas)) + 1 if usadas else 0  # sempre depois da maior letra já usada (n1j -> n1k), nunca reaproveita lacuna antiga
    for a in LETRAS[inicio:]:
        if (cand := "n1" + a) not in usados:
            return cand
    raise ChamadorErro("sem prefixo livre de uma letra")


def decidir_proxima(entrada, agora, *, root: Path = ROOT, parada_manual: bool = False) -> dict:
    """Ação do decisor com os limites do repositório (ausentes: PARAR) e os ids já usados no `entrada`."""
    usados = [i["pedido_eng"] for i in _historico(entrada, root)[0] if i["pedido_eng"]]  # ids de TODAS as rodadas (inclusive de versão antiga) nunca se repetem
    return guardas.decidir(ler_execucoes(entrada, root), carregar_limites(root), agora, parada_manual=parada_manual, eng_ids_usados=usados)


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
    comando_kit = _json(kit_dir / arquivo)
    kit_sha = hashlib.sha256((((comando_kit or {}).get("params") or {}).get("prompt") or "").encode("utf-8")).hexdigest() if isinstance(comando_kit, dict) else None
    vigente = _historico(entrada, root)[1].get(prompt)
    if kit_sha is None or (vigente is not None and kit_sha != vigente):
        raise ChamadorErro("prompt do kit difere da versão vigente da amostra: mudar o prompt reinicia a amostra e é decisão dele")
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


def passo(entrada, ops: Operacoes, *, kit_dir: Path, root: Path = ROOT, agora=None, efetivar: bool = False) -> dict:
    """UM passo do chamador: sincroniza o `entrada`, pergunta ao decisor e, só com `efetivar` e ordem EXECUTAR, executa UMA vez. Sem `efetivar` é ensaio (nenhum efeito além do `pull`)."""
    ops.sincronizar(Path(entrada))
    acao = decidir_proxima(entrada, agora or agora_utc(), root=root)
    if acao.get("acao") != "EXECUTAR" or not efetivar:
        return {"decisao": acao, "executado": False}
    return {"decisao": acao, "executado": True, "resultado": executar(entrada, acao, ops, kit_dir=kit_dir, root=root)}


def main(argv=None) -> int:
    import argparse
    import tempfile
    p = argparse.ArgumentParser(description="PTE-06: um passo do chamador da amostra da ponte (ensaio por padrão).")
    p.add_argument("--entrada", required=True, help="clone do repositório `entrada` (com permissão de escrita)")
    p.add_argument("--efetivar", action="store_true", help="executa UMA ordem EXECUTAR (escreve no entrada, abre a issue N1X e espera a resposta); sem isto é só ensaio")
    a = p.parse_args(argv)
    with tempfile.TemporaryDirectory() as kit:
        r = passo(Path(a.entrada), OperacoesReais(), kit_dir=Path(kit) / "kit", efetivar=a.efetivar)
    print(json.dumps(r, ensure_ascii=False, indent=2, sort_keys=True))
    return 0



class OperacoesReais(Operacoes):
    """Implementação com git e gh. O executor (`run`) e a espera (`dormir`) são injetados: os testes usam falsos. Sem credencial aqui: usa o que o ambiente já tem."""

    def __init__(self, root: Path = ROOT, propostas: str = "config/propostas_tutor_n1h.json", repo: str = "Andraus35/ufms-meu-estudo-entrada",
                 run=subprocess.run, dormir=time.sleep, espera_max_s: int = 900, sondagem_s: int = 20):
        self.root, self.propostas, self.repo, self.run, self.dormir = Path(root), propostas, repo, run, dormir
        self.espera_max_s, self.sondagem_s = espera_max_s, sondagem_s

    def _cmd(self, args: list, cwd=None) -> str:
        r = self.run(args, cwd=cwd, capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            raise ChamadorErro(f"falhou: {' '.join(args[:3])} (código {r.returncode})")
        return r.stdout

    def _propostas_vigentes(self) -> str:
        """Arquivo de propostas do kit: o padrão, ou o único arquivo citado pelas aprovações dele (arquivos diferentes: falha fechada)."""
        arquivos = {a["propostas"] for a in prompts_aprovados(self.root).values()}
        if len(arquivos) > 1:
            raise ChamadorErro("aprovações apontam para arquivos de propostas diferentes")
        return next(iter(arquivos)) if arquivos else self.propostas

    def preparar_kit(self, prefixo: str, saida: Path) -> None:
        self._cmd([sys.executable, str(self.root / "scripts" / "zapia_n1_prep.py"), "--saida", str(saida), "--prefixo", prefixo, "--propostas", str(self.root / self._propostas_vigentes())])

    def publicar(self, entrada: Path, caminhos: list, mensagem: str) -> None:
        git = ["git", "-C", str(entrada)]
        self._cmd(git + ["add", "--"] + list(caminhos))
        self._cmd(git + ["commit", "-m", mensagem])
        self._cmd(git + ["push", "origin", "HEAD"])
        local = self._cmd(git + ["rev-parse", "HEAD"]).strip()
        ramo = self._cmd(git + ["rev-parse", "--abbrev-ref", "HEAD"]).strip()
        remoto = self._cmd(git + ["ls-remote", "origin", f"refs/heads/{ramo}"]).split()
        if not remoto or remoto[0] != local:  # leitura de volta: o remoto precisa ter o commit
            raise ChamadorErro("leitura de volta: o remoto não tem o commit publicado")

    def abrir_issue(self, titulo: str) -> str:
        return self._cmd(["gh", "api", f"repos/{self.repo}/issues", "-f", f"title={titulo}", "--jq", ".created_at"]).strip()

    def esperar_resposta(self, eng_id: str):
        limite = 0
        while True:
            saida = self._cmd(["gh", "api", f"repos/{self.repo}/issues?state=all&per_page=30&sort=created&direction=desc", "--jq",
                               f'.[]|select(.title=="RESP {eng_id}")|.created_at'])
            achados = saida.split()
            if achados:
                return achados[0]
            if limite >= self.espera_max_s:
                return None
            self.dormir(self.sondagem_s)
            limite += self.sondagem_s

    def sincronizar(self, entrada: Path) -> None:
        self._cmd(["git", "-C", str(entrada), "pull", "--ff-only"])


if __name__ == "__main__":
    sys.exit(main())
