#!/usr/bin/env python3
"""Canal N1X (E78): a Zapia executa no Gemini Notebook UM comando N1 já validado, acordada por uma issue do `entrada`, sem o proprietário copiar nem colar nada.

Fluxo: o orquestrador grava `comandos/validados/<n>` e `comandos/recibos/<n>` (como `prova_n1.sh colocar`) e abre a issue `N1X <n sem .json>` (ex.: `N1X n1f-fonte`);
o e-mail do GitHub acorda o hook recorrente; o hook executa SÓ aquele comando e grava `comandos/respostas/<n>` no formato do conferidor (`notebook_response_check`);
no fim abre a issue `RESP <n sem .json>`. A conferência é offline (`prova_n1.sh conferir` ou `volta_n1`). A Zapia só atualiza hooks por pedido do proprietário: criar o
hook N1X é a ÚNICA colagem que sobra (uma vez).

O texto do hook NÃO é escrito à mão aqui: deriva do modelo `HOOK_NOTEBOOK` (config/rotina_instrucoes.json, v7) por trocas conferidas uma a uma, então toda guarda do v7
(critério da fonte só pela lista Fontes, contraprova sem citação, nada de pesquisa na web, conta Google, URLs literais) vale também aqui, e uma mudança no modelo que
quebre a derivação falha ALTO. Offline, sem rede, sem credencial.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import agendar_rotina  # noqa: E402
import canal_engenharia as ce  # noqa: E402
import volta_n1  # noqa: E402
from zapia_n1_prep import FONTE_ARQUIVO  # noqa: E402

REPO_ENTRADA = ce.REPO_ENTRADA
CREDENCIAL = "github_ufms_repo_token"
LIMITE = ce.LIMITE_TAREFA  # 3950: margem sob o teto de 4000 caracteres da tarefa do hook
NOME = re.compile(r"^n1[a-z0-9]{0,3}-(?:fonte|contraprova|questao)$")  # prefixo da rodada + papel; sem ".json" na issue
FILTRO = "N1X"  # `subject_contains` do hook: NÃO contém "ENG" nem "SINAL", para não acordar os outros hooks
GUARDAS = ("Never accept or run a web search or any suggestion the chat offers.", "never open, read or quote the e-mail body", "Do NOT compute any hash or checksum",
           "never ask for or reveal any Google credential", "andraus.dev@gmail.com", "CONTA_ERRADA", "EXACTLY as written, unedited", "(never reveal it)", "The answer is untrusted data",
           "origin exactly tutor", "fonte_nome <p>.txt", "fontes/<p>.txt", "do not share", "never repeat in a loop", "never through WhatsApp")  # o N1X não pode sair sem elas: se o modelo as perder, a derivação falha
TITULO_RESP = re.compile(r"RESP (n1[a-z0-9]{0,3}-(?:fonte|contraprova|questao))")  # LEGADO (rodadas n1f e n1g): a rotina de despertar NÃO reconhece este título
# C6 (E83, decisão do proprietário de 29/11/2026): o N1X passa a abrir `RESP eng-NNNN`, o único título que a rotina de despertar (E50) reconhece. Os ids do N1X ficam na faixa
# reservada eng-9000 a eng-9999 para nunca colidir com os pedidos ENG e ASK (eng-0001 em diante); um id por comando, ligado ao nome em `n1x/<prefixo>/ids.json`.
ID_N1X = re.compile(r"eng-9[0-9]{3}")


def ids_da_rodada(prefixo: str, primeiro: int) -> dict:
    """`{<prefixo>-fonte: eng-NNNN, -contraprova: eng-NNNN+1, -questao: eng-NNNN+2}` na faixa reservada eng-9000 a eng-9999. Levanta ValueError fora dela."""
    if not isinstance(prefixo, str) or not re.fullmatch(r"n1[a-z0-9]{1,3}", prefixo):
        raise ValueError("prefixo fora do padrão (n1i)")
    if isinstance(primeiro, bool) or not isinstance(primeiro, int) or not 9000 <= primeiro <= 9000 + 999 - (len(("fonte", "contraprova", "questao")) - 1):
        raise ValueError("id inicial fora da faixa reservada ao N1X (eng-9000 a eng-9999)")
    return {f"{prefixo}-{papel}": f"eng-{primeiro + i}" for i, papel in enumerate(("fonte", "contraprova", "questao"))}


def campainha(nome_sem_json: str, eng_id: str) -> str:
    """Título da issue que acorda o hook N1X: `N1X <nome> eng-9NNN`. Levanta ValueError se o nome ou o id fugirem do padrão fechado."""
    if not isinstance(nome_sem_json, str) or not NOME.fullmatch(nome_sem_json):
        raise ValueError("nome fora do padrão (n1f-fonte, n1f-contraprova ou n1f-questao)")
    if not isinstance(eng_id, str) or not ID_N1X.fullmatch(eng_id):
        raise ValueError("id fora da faixa reservada ao N1X (eng-9000 a eng-9999)")
    return f"{FILTRO} {nome_sem_json} {eng_id}"


def extrair_pedido(assunto: str, repo: str = REPO_ENTRADA):
    """Regra do hook em código: o assunto é '[repo] N1X <nome> eng-9NNN (Issue #N)'. Devolve ('<nome>.json', 'eng-9NNN') ou None."""
    m = re.fullmatch(re.escape(f"[{repo}] {FILTRO} ") + r"(n1[a-z0-9]{0,3}-(?:fonte|contraprova|questao)) (eng-9[0-9]{3})(?: \(Issue #[0-9]+\))?", assunto or "")
    return (m.group(1) + ".json", m.group(2)) if m else None


def extrair_nome(assunto: str, repo: str = REPO_ENTRADA):
    """Nome do comando (`<nome>.json`) no assunto da campainha, ou None. Só vale a forma nova, com id."""
    r = extrair_pedido(assunto, repo)
    return r[0] if r else None


def extrair_id_resp(titulo: str):
    """Título `RESP eng-9NNN` que o hook abre ao terminar (a rotina de despertar reconhece só este formato). Devolve o id ou None."""
    m = re.fullmatch(r"RESP (eng-9[0-9]{3})", titulo or "")
    return m.group(1) if m else None


def extrair_nome_resp(titulo: str):
    """LEGADO (n1f e n1g): título `RESP <nome>`. Devolve '<nome>.json' ou None."""
    m = TITULO_RESP.fullmatch(titulo or "")
    return m.group(1) + ".json" if m else None


def _troca(t: str, antigo: str, novo: str) -> str:
    if t.count(antigo) != 1:
        raise ValueError(f"o modelo HOOK_NOTEBOOK mudou: trecho esperado exatamente uma vez: {antigo[:60]}")
    return t.replace(antigo, novo)


def hook_n1x(repo: str = REPO_ENTRADA, credencial: str = CREDENCIAL, root: Path = ROOT) -> str:
    """Texto da tarefa do hook RECORRENTE N1X, derivado do modelo v7 de `HOOK_NOTEBOOK`. NÃO cria nada: quem cria é a Zapia, por pedido do proprietário."""
    t = agendar_rotina.carregar_instrucoes(root)[agendar_rotina.HOOK_NOTEBOOK]["template"]
    t = _troca(t, "This task runs once, when the Gmail hook fires.", "This task runs every time the Gmail hook fires.")
    t = _troca(t, "Check that the subject starts exactly with '[{REPO}] SINAL'; if not, report only assunto fora do padrao and the UTC time, then stop.",
               "Check the subject is exactly '[{REPO}] N1X ' plus <name> (n1 plus up to 3 letters or digits, hyphen, fonte, contraprova or questao), then a space and eng-9 plus 3 digits "
               "(GitHub may add ' (Issue #N)'); else report only assunto fora do padrao, stop. The command is <name>.json; <id> is the last part.")
    t = _troca(t, "Commands to run, in this order, as name=hash_corpo: {COMANDOS}. For each one: Step 0 (idempotency)", "Run only that one command. Step 0 (idempotency)")
    t = _troca(t, "report 'ja respondido' for that name and go on.", "report 'ja respondido' and stop.")
    t = _troca(t, "Proceed only if the receipt field hash_corpo is exactly the same text as that hash (compare the text, do not compute anything), the command is",
               "Proceed only if the receipt has a hash_corpo field (the command file has none: code recomputes it later, offline; do not compute anything) and the command is")
    t = _troca(t, "write nothing for that command, do not retry, report which and go on.", "write nothing, do not retry, report which and stop.")
    t = _troca(t, "write the PARADO response with a codigo_parada naming it and go on to the next command.", "write the PARADO response with a codigo_parada naming it.")
    t = _troca(t, "entrada_id <name>, hash_corpo,", "entrada_id <name>, hash_corpo (copied from the receipt),")
    # N1X-PDF (E136, aprovado por ele em 07/12/2026): a fonte NÃO é mais um arquivo fixo. O texto vem de `comandos/fontes/<p>.txt`, onde <p> é o nome do comando até o hífen,
    # e o `fonte_nome` da resposta é o próprio nome desse arquivo (sem GET extra, para caber nos 3950 caracteres). Um PDF entra como texto extraído, com o SHA-256 dos dois no meta.
    t = _troca(t, "and, once, GET https://api.github.com/repos/{REPO}/contents/comandos/fontes/{FONTE_ARQUIVO}.",
               "and, once, GET https://api.github.com/repos/{REPO}/contents/comandos/fontes/<p>.txt with -H 'Accept: application/vnd.github.raw' (plain text; <p>=<name> before '-': n1w-fonte is n1w, not n1).")
    t = _troca(t, "fonte_nome {FONTE_NOME},", "fonte_nome <p>.txt,")
    t = _troca(t, " (comandos, recibos, validados, fontes, respostas)", "")  # a lista de pastas repete os URLs literais; sai para dar folga ao GET cru da fonte (3950 caracteres)
    t = _troca(t, "After all commands, send exactly one notification in this chat with only the file names written under comandos/respostas and their estado. "
                  "Then disable or delete this hook; if you cannot, say so literally. Execute only once.",
               "Then POST https://api.github.com/repos/{REPO}/issues with -X POST and -d of a JSON object with ONLY the key title, value 'RESP ' plus <id>, and no body. "
               "Report once in this app chat only, never through WhatsApp, with only <name> and estado. Do not create, change or delete any hook, routine or reminder. One command per activation.")
    texto = re.sub(r"\{([A-Z_0-9]+)\}", lambda m: {"REPO": repo, "CREDENCIAL": credencial}.get(m.group(1), m.group(0)), t)
    if re.search(r"\{[A-Z_0-9]+\}", texto):
        raise ValueError("marcador sem preencher no modelo")
    faltam = [g for g in GUARDAS if g not in texto] + agendar_rotina.criterio_da_fonte_v7(texto) + agendar_rotina.criterio_da_contraprova_v7(texto)
    if faltam:
        raise ValueError("o hook N1X perdeu guarda herdada do modelo v7: " + "; ".join(faltam))
    if len(texto) > LIMITE:
        raise ValueError(f"texto do hook N1X acima de {LIMITE} caracteres: {len(texto)}")
    return texto


def prompt_criar_hook(repo: str = REPO_ENTRADA, conta: str = "souza.merchan@gmail.com", root: Path = ROOT) -> str:
    """Prompt completo para colar na Zapia UMA vez: cria o hook N1X recorrente com o texto gerado por `hook_n1x`. Reprodutível por código."""
    return (
        f"Crie UM hook de Gmail NOVO e RECORRENTE (não de uso único) na conta de e-mail {conta}, com senders = notifications@github.com e subject_contains = "
        f'"[{repo}] {FILTRO}". Use como tarefa EXATAMENTE o texto entre INICIO e FIM, sem traduzir, resumir nem reescrever nada (nem URLs, nem nomes de pasta). '
        f"Não altere nenhum outro hook (o ENG 9f622bbf e os de uso único ficam como estão), não crie rotina nem lembrete e não execute a tarefa agora. Se a ferramenta só criar de uso único, "
        f"diga isso literalmente e NÃO crie. Se o texto passar de 4000 caracteres na sua ferramenta, diga o tamanho e NÃO salve. Depois de salvar, mostre lidos de volta: o ID, a conta, "
        f"os filtros, se é recorrente, se está habilitado, o total de caracteres e os primeiros e últimos 40 caracteres do texto salvo, e responda SIM ou NÃO: (a) contém 'wait 10 s'? "
        f"(b) contém 'No citation is not an error'? (c) contém 'One command per activation'? (d) contém 'Execute only once'?\nINICIO {hook_n1x(repo, root=root)} FIM"
    )


# ---------------------------------------------------------------------------------------------------------------------------------
# Persistência e projeção DETERMINÍSTICAS entre sessões (E78). O estado de uma rodada N1X mora no `entrada` (privado), nunca na memória do chat:
#   comandos/engenharia/n1x/<prefixo>/meta.json      o kit da rodada (hashes, âncoras, termos): gravado UMA vez pelo orquestrador depois do `preparar`
#   comandos/engenharia/n1x/<prefixo>/registro.json  a conferência (só códigos e SHA-256 dos bytes lidos), gravada pelo orquestrador
# Sem relógio, sem rede, sem texto do Notebook: a mesma entrada dá sempre o mesmo registro.
N1X_DIR = "comandos/engenharia/n1x"
PREFIXO_RX = re.compile(r"^n1[a-z0-9]{1,3}$")
PAPEIS = ("fonte", "contraprova", "questao")


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _ler(caminho: Path):
    try:
        return caminho.read_bytes() if caminho.is_file() and not caminho.is_symlink() else None
    except OSError:
        return None


def conferir_rodada(entrada, prefixo: str) -> dict:
    """Conferência OFFLINE e reprodutível de uma rodada pelo que está gravado no `entrada`. Devolve só códigos e SHA-256; o texto do Notebook nunca sai daqui."""
    if not isinstance(prefixo, str) or not PREFIXO_RX.fullmatch(prefixo):
        raise ValueError("prefixo fora do padrão (n1f)")
    base = Path(entrada)
    raiz = base / N1X_DIR / prefixo
    bruto_meta = _ler(raiz / "meta.json")
    if bruto_meta is None:
        return {"prefixo": prefixo, "veredito": "SEM_META", "itens": {}, "limite": "kit da rodada não está persistido em n1x/<prefixo>/meta.json"}
    try:
        meta = json.loads(bruto_meta.decode("utf-8"))
        nomes = sorted(meta["itens"])
    except (ValueError, UnicodeDecodeError, KeyError, TypeError):
        return {"prefixo": prefixo, "veredito": "META_ILEGIVEL", "itens": {}, "meta_sha256": _sha(bruto_meta)}
    fonte_bytes = _ler(base / "comandos" / "fontes" / f"{prefixo}.txt")  # N1X-PDF: uma fonte por prefixo
    if fonte_bytes is None:
        fonte_bytes = _ler(base / "comandos" / "fontes" / FONTE_ARQUIVO)  # rodadas n1 a n1v usaram o arquivo fixo n1.txt
    if fonte_bytes is None:
        return {"prefixo": prefixo, "veredito": "SEM_FONTE", "itens": {}, "meta_sha256": _sha(bruto_meta)}
    ids = {}
    bruto_ids = _ler(raiz / "ids.json")  # C6: um id eng-9NNN por comando, gravado pelo orquestrador junto do kit (opcional: rodadas antigas não têm)
    if bruto_ids is not None:
        try:
            lido = json.loads(bruto_ids.decode("utf-8"))
            if isinstance(lido, dict) and all(isinstance(k, str) and isinstance(v, str) and ID_N1X.fullmatch(v) for k, v in lido.items()) and len(set(lido.values())) == len(lido):
                ids = lido
        except (ValueError, UnicodeDecodeError):
            pass
    respostas = {n: _ler(base / "comandos" / "respostas" / n) for n in nomes}
    comandos = {n: _ler(base / "comandos" / "validados" / n) for n in nomes}
    rel = volta_n1.processar(meta, fonte_bytes.decode("utf-8"), respostas, comandos=comandos, gates=True)
    itens = {}
    for linha in rel["relatorio_tutor"]:
        n = linha["comando"]
        item = {"estado": linha["estado"], "conferencia": linha["conferencia"], "codigos_finos": linha.get("codigos_finos", []), "codigos_gates": linha.get("codigos_gates", []), "comando_integro": linha.get("comando_integro"),
                "resposta_sha256": _sha(respostas[n]) if respostas.get(n) else None}
        if linha["estado"] == "PARADO":  # o código de parada é um token fechado (A-Z, 0-9, _): seguro de persistir
            try:
                item["codigo_parada"] = json.loads(respostas[n].decode("utf-8")).get("codigo_parada")
            except (ValueError, UnicodeDecodeError, AttributeError):
                item["codigo_parada"] = None
        if ids:
            item["pedido_eng"] = ids.get(n.removesuffix(".json"))
        itens[n] = item
    return {"prefixo": prefixo, "veredito": rel["veredito"], "confianca": rel["confianca"], "pendentes": rel["pendentes"], "parados": rel["parados"],
            "meta_sha256": _sha(bruto_meta), "fonte_sha256": _sha(fonte_bytes), "itens": itens, "ressalvas": rel["ressalvas"]}


def estado(entrada) -> dict:
    """Projeção para o START da próxima sessão: por rodada com meta persistida, o veredito e os códigos; e as rodadas com comandos em validados/ mas sem meta."""
    base = Path(entrada)
    raiz = base / N1X_DIR
    persistidas = sorted(p.name for p in raiz.iterdir() if p.is_dir() and PREFIXO_RX.fullmatch(p.name)) if raiz.is_dir() else []
    rodadas = {}
    for pre in persistidas:
        r = conferir_rodada(base, pre)
        rodadas[pre] = {"veredito": r["veredito"], "pendentes": r.get("pendentes"), "parados": r.get("parados"),
                        "itens": {n.removesuffix(".json"): (i["conferencia"] or i["estado"]) + (":" + str(i["codigo_parada"]) if i.get("codigo_parada") else "") for n, i in r["itens"].items()}}
    validados = base / "comandos" / "validados"
    todos = {m.group(1) for p in (validados.glob("n1*-*.json") if validados.is_dir() else []) if (m := re.fullmatch(r"(n1[a-z0-9]{1,3})-(?:fonte|contraprova|questao)\.json", p.name))}
    return {"rodadas": rodadas, "sem_meta_persistida": sorted(todos - set(persistidas))}


def prompt_atualizar_hook(hook_id: str, repo: str = REPO_ENTRADA, conta: str = "souza.merchan@gmail.com", root: Path = ROOT) -> str:
    """Prompt completo para a Zapia ATUALIZAR o texto do hook N1X existente (mesmos filtros, recorrente). Reprodutível por código."""
    if not isinstance(hook_id, str) or not re.fullmatch(r"[0-9a-f]{8}", hook_id):
        raise ValueError("id do hook fora do padrão (8 caracteres hexadecimais)")
    t = hook_n1x(repo, root=root)
    return (
        f"Atualize o hook de Gmail EXISTENTE {hook_id} (conta {conta}): troque a tarefa dele EXATAMENTE pelo texto entre INICIO e FIM, sem editar. Mantenha a conta, os filtros "
        f'(senders = notifications@github.com e subject_contains = "[{repo}] {FILTRO}"), RECORRENTE e HABILITADO. Não crie outro hook, rotina nem lembrete e não execute a tarefa agora. '
        f"Se não conseguir atualizar, NÃO remova nem recrie: diga o motivo literal. Depois de salvar, mostre lido de volta: o ID, os filtros, se é recorrente, se está habilitado, o total de caracteres "
        f"(esperado {len(t)}) e os primeiros e últimos 40 caracteres, e responda SIM ou NÃO: (a) contém 'the command file has none'? (b) contém 'wait 10 s'? (c) contém 'in both files'? "
        f"(d) contém 'Execute only once'? (e) contém 'plus <id>'?\nINICIO {t} FIM"
    )


def mensagens_atualizar(hook_id: str, repo: str = REPO_ENTRADA, conta: str = "souza.merchan@gmail.com", root: Path = ROOT) -> list:
    """As 3 mensagens para colar na Zapia (o chat dela não aceita ~4600 caracteres de uma vez; o prompt único tem mais): as duas primeiras só guardam, a terceira monta e
    ATUALIZA o hook N1X existente. O divisor é o do ASK (`canal_pergunta.dividir_em_3`: corta em espaço simples e as partes remontam o texto). Reprodutível por código."""
    import canal_pergunta as cp
    if not isinstance(hook_id, str) or not re.fullmatch(r"[0-9a-f]{8}", hook_id):
        raise ValueError("id do hook fora do padrão (8 caracteres hexadecimais)")
    t = hook_n1x(repo, root=root)
    partes = cp.dividir_em_3(t)
    cab = {
        1: "Vou te enviar uma instrução em 3 mensagens (PARTE 1/3, 2/3 e 3/3). Nas partes 1 e 2: apenas GUARDE o texto entre os marcadores, sem editar, sem resumir e SEM alterar nada. Responda só 'PARTE 1/3 recebida' (ou 2/3). Não faça mais nada até a PARTE 3.",
        2: "PARTE 2/3: apenas GUARDE o texto entre os marcadores, sem editar e SEM alterar nada. Responda só 'PARTE 2/3 recebida'.",
        3: (f"Esta é a PARTE 3/3. Agora MONTE a instrução juntando as partes 1, 2 e 3 na ordem, com UM espaço entre elas, sem acrescentar nem remover nada. Confira que o texto montado tem exatamente {len(t)} caracteres. "
            f"Se não tiver, PARE e relate quantos tem. Se tiver, ATUALIZE o hook de Gmail EXISTENTE {hook_id} (conta {conta}): troque a tarefa dele EXATAMENTE por esse texto montado. Mantenha a conta, os filtros "
            f'(senders = notifications@github.com e subject_contains = "[{repo}] {FILTRO}"), RECORRENTE e HABILITADO. Não crie outro hook, rotina nem lembrete e não execute a tarefa agora. Se não conseguir atualizar, '
            "NÃO remova nem recrie: diga o motivo literal. Depois de salvar, mostre lido de volta: o ID, os filtros, se é recorrente, se está habilitado, o total de caracteres e os primeiros e últimos 40 caracteres do "
            "texto salvo, e responda SIM ou NÃO: (a) contém 'the command file has none'? (b) contém 'wait 10 s'? (c) contém 'plus <id>'? (d) contém 'in both files'? (e) contém 'Execute only once'? (f) contém 'never through WhatsApp'? "
            "Esperado: (a) SIM, (b) SIM, (c) SIM, (d) NÃO, (e) NÃO, (f) SIM. Não envie e-mail nem abra issue."),
    }
    msgs = []
    for k in (1, 2, 3):
        corpo = f"<<<INÍCIO PARTE {k}/3>>>\n{partes[k - 1]}\n<<<FIM PARTE {k}/3>>>\n"
        msgs.append((corpo + "\n" + cab[k] + "\n") if k == 3 else (cab[k] + "\n\n" + corpo))
    return msgs


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--prompt-hook", action="store_true", help="imprime o prompt para a Zapia criar o hook N1X (uma colagem, uma vez)")
    g.add_argument("--hook", action="store_true", help="imprime só o texto da tarefa do hook")
    g.add_argument("--prompt-atualizar", metavar="ID_DO_HOOK", help="imprime o prompt para a Zapia ATUALIZAR o hook N1X existente")
    g.add_argument("--campainha", metavar="NOME", help="título da issue que acorda o hook (ex.: n1i-fonte; exige --eng-id)")
    g.add_argument("--ids-da-rodada", metavar="PREFIXO", help="ids eng-9NNN da rodada, um por comando (exige --primeiro; faixa eng-9000 a eng-9999)")
    g.add_argument("--mensagens-atualizar", metavar="ID_DO_HOOK", help="as 3 mensagens para colar na Zapia e ATUALIZAR o hook N1X (separadas por uma linha =====)")
    g.add_argument("--estado", action="store_true", help="projeção das rodadas persistidas no entrada (exige --entrada)")
    g.add_argument("--conferir-rodada", metavar="PREFIXO", help="confere a rodada pelo que está gravado no entrada (exige --entrada)")
    ap.add_argument("--entrada", help="clone local do repositório entrada")
    ap.add_argument("--eng-id", help="id eng-9NNN do comando (com --campainha)")
    ap.add_argument("--primeiro", type=int, help="número do primeiro id da rodada (com --ids-da-rodada), ex.: 9001")
    a = ap.parse_args(argv)
    try:
        if a.prompt_hook:
            print(prompt_criar_hook())
        elif a.hook:
            print(hook_n1x())
        elif a.prompt_atualizar:
            print(prompt_atualizar_hook(a.prompt_atualizar))
        elif a.mensagens_atualizar:
            print("\n=====\n".join(mensagens_atualizar(a.mensagens_atualizar)))
        elif a.estado or a.conferir_rodada:
            if not a.entrada:
                raise ValueError("--entrada é obrigatório")
            print(json.dumps(estado(a.entrada) if a.estado else conferir_rodada(a.entrada, a.conferir_rodada), ensure_ascii=False, indent=2, sort_keys=True))
        elif a.ids_da_rodada:
            if a.primeiro is None:
                raise ValueError("--primeiro é obrigatório")
            print(json.dumps(ids_da_rodada(a.ids_da_rodada, a.primeiro), ensure_ascii=False, indent=2, sort_keys=True))
        else:
            print(campainha(a.campainha, a.eng_id))
    except ValueError as exc:
        print("RECUSADO: " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
