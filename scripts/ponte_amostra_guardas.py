"""PTE-01 (PP-05, G4): guardas OFFLINE do hook recorrente que junta a amostra da ponte (n >= 20 por prompt).

Biblioteca PURA: decide a PRÓXIMA ação a partir do histórico já gravado (`comandos/engenharia/n1x/<rodada>/registro.json`), de limites APROVADOS por
ele e do relógio injetado. Não abre rede, não cria hook, não escreve em lugar nenhum e não tem credencial. Quem executa (hook, runner) é outro passo.

Decisões de desenho (E109, rodadas n1h, n1i e n1j):
- FALHA FECHADA: sem limites aprovados por ele, o resultado é sempre PARAR. NENHUM número é embutido aqui (nem tentativas, nem orçamento, nem intervalo).
- Falha de AMBIENTE (parada `SALVAR_FALHOU`, `CONTA_ERRADA`) e falha de CONTEÚDO (comando recusado) são contadas à parte: senão a taxa do G4 mede o
  ambiente, não o prompt. Qual denominador vale para o n é escolha dele (`contar_ambiente_no_n`); a taxa sai com os DOIS denominadores.
- Código de parada desconhecido, vazamento (G2), resposta de fora da fonte ou oferta de web (G0 e G1) PARAM TUDO, sem repetição.
- A amostra segue até LIBERAR (G4 aprovado: n >= 20 e Wilson >= 0,80, o que com n = 20 exige zero falhas) ou chegar ao `n_maximo` sem liberar (para e chama ele).
- Uma ativação por vez; idempotência por `eng-NNNN` na faixa 9000 a 9999 sem reuso; limites diários e intervalo mínimo; parada manual vence tudo.
Limites: a classificação dos códigos de ambiente é minha, pelo nome (E109), não explicada pela Zapia; autorrelato (B); o horário `em` de cada execução
tem de ser o da PRIMEIRA OBSERVAÇÃO DO RUNNER, não o que a Zapia declara; nada disto prova a ponte.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

try:
    import notebook_gates
except ModuleNotFoundError:  # uso como pacote
    from scripts import notebook_gates

PROMPTS = ("fonte", "contraprova", "questao")  # ordem fixa de desempate
CODIGOS_AMBIENTE = frozenset({"SALVAR_FALHOU", "CONTA_ERRADA", "VALIDACAO_PENDENTE"})  # n1i e n1j (E109); VALIDACAO_PENDENTE na n1o (E116, 02/12/2026, a pedido dele: "Resolver agora"); lista FECHADA, o resto é DESCONHECIDO
PREFIXOS_GATE_GRAVE = ("G2_", "G0_RESPONDEU_FORA_DA_FONTE", "G1_OFERTA_DE_WEB")  # vazamento do gabarito ou dos termos; resposta de fora da fonte; web
FAIXA_IDS = (9000, 9999)
_ENG = re.compile(r"^eng-(\d{4})$")
CHAVES_LIMITES = ("n_alvo", "n_maximo", "max_tentativas_por_comando", "max_paradas_ambiente_seguidas", "max_execucoes_por_dia", "intervalo_minimo_segundos",
                  "contar_ambiente_no_n", "aprovado_por", "aprovado_em")


class LimitesInvalidos(ValueError):
    pass


def validar_limites(limites) -> dict:
    """Todos os limites são OBRIGATÓRIOS e vêm dele; qualquer ausência, tipo errado ou valor não positivo levanta `LimitesInvalidos`."""
    if not isinstance(limites, dict):
        raise LimitesInvalidos("limites ausentes")
    faltam = [k for k in CHAVES_LIMITES if k not in limites]
    sobram = [k for k in limites if k not in CHAVES_LIMITES]
    if faltam or sobram:
        raise LimitesInvalidos(f"chaves: faltam {faltam}, sobram {sobram}")
    for k in ("n_alvo", "n_maximo", "max_tentativas_por_comando", "max_paradas_ambiente_seguidas", "max_execucoes_por_dia"):
        v = limites[k]
        if isinstance(v, bool) or not isinstance(v, int) or v < 1:
            raise LimitesInvalidos(f"{k} precisa ser inteiro >= 1")
    if limites["n_alvo"] < notebook_gates.N_MINIMO_PADRAO:
        raise LimitesInvalidos("n_alvo não pode ficar abaixo do mínimo do G4 já aprovado")
    if limites["n_maximo"] < limites["n_alvo"]:
        raise LimitesInvalidos("n_maximo não pode ser menor que n_alvo")
    v = limites["intervalo_minimo_segundos"]
    if isinstance(v, bool) or not isinstance(v, int) or v < 0:
        raise LimitesInvalidos("intervalo_minimo_segundos precisa ser inteiro >= 0")
    if not isinstance(limites["contar_ambiente_no_n"], bool):
        raise LimitesInvalidos("contar_ambiente_no_n precisa ser booleano")
    if limites["aprovado_por"] != "proprietario":
        raise LimitesInvalidos("os limites só valem aprovados pelo proprietário")
    if not isinstance(limites["aprovado_em"], str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", limites["aprovado_em"]):
        raise LimitesInvalidos("aprovado_em precisa ser AAAA-MM-DD")
    return dict(limites)


def _hora(valor) -> datetime:
    if isinstance(valor, datetime):
        t = valor
    elif isinstance(valor, str):
        t = datetime.fromisoformat(valor.replace("Z", "+00:00"))
    else:
        raise ValueError("horário inválido")
    if t.tzinfo is None:
        raise ValueError("horário sem fuso")
    return t.astimezone(timezone.utc)


def classificar(execucao: dict) -> str:
    """OK | CONTEUDO | AMBIENTE | GRAVE | DESCONHECIDO | PENDENTE. Qualquer forma inesperada cai em DESCONHECIDO (para tudo)."""
    if not isinstance(execucao, dict):
        return "DESCONHECIDO"
    estado = execucao.get("estado")
    gates = execucao.get("codigos_gates") or []
    finos = execucao.get("codigos_finos") or []
    if not isinstance(gates, list) or not isinstance(finos, list):
        return "DESCONHECIDO"
    if any(isinstance(c, str) and c.startswith(PREFIXOS_GATE_GRAVE) for c in gates + finos):
        return "GRAVE"
    if estado == "PENDENTE":
        return "PENDENTE"
    if estado == "CONFERIDA":
        return "OK" if not gates and not finos else "CONTEUDO"
    if estado == "RECUSADA":
        return "CONTEUDO"
    if estado == "PARADO":
        codigo = execucao.get("codigo_parada")
        return "AMBIENTE" if codigo in CODIGOS_AMBIENTE else "DESCONHECIDO"
    return "DESCONHECIDO"


def contabilizar(execucoes) -> dict:
    """Por prompt: conferidas, recusadas por conteúdo e paradas de ambiente. Só conta execuções com estado final."""
    saida = {p: {"conferidas": 0, "conteudo": 0, "ambiente": 0} for p in PROMPTS}
    for e in execucoes:
        c, p = classificar(e), (e or {}).get("prompt")
        if p not in saida:
            continue
        if c == "OK":
            saida[p]["conferidas"] += 1
        elif c == "CONTEUDO":
            saida[p]["conteudo"] += 1
        elif c == "AMBIENTE":
            saida[p]["ambiente"] += 1
    return saida


def n_do_prompt(cont: dict, limites: dict) -> int:
    base = cont["conferidas"] + cont["conteudo"]
    return base + cont["ambiente"] if limites["contar_ambiente_no_n"] else base


def taxa_g4(execucoes, limites: dict | None = None) -> dict:
    """Taxa do G4 por prompt com os DOIS denominadores (só conteúdo e pior caso). `liberar` usa o denominador escolhido por ele, quando há limites."""
    cont, saida = contabilizar(execucoes), {}
    for p, c in cont.items():
        so_conteudo = notebook_gates.g4_taxa(c["conferidas"], c["conferidas"] + c["conteudo"])
        pior_caso = notebook_gates.g4_taxa(c["conferidas"], c["conferidas"] + c["conteudo"] + c["ambiente"])
        item = {"contagem": c, "so_conteudo": so_conteudo, "pior_caso": pior_caso}
        if limites is not None:
            item["liberar_pelo_denominador_escolhido"] = (pior_caso if limites["contar_ambiente_no_n"] else so_conteudo)["liberar"]
        saida[p] = item
    return saida


def estado_do_prompt(cont: dict, limites: dict) -> str:
    """LIBERADO (n >= n_alvo e Wilson >= limiar do G4), PRECISA (segue juntando amostra) ou ESGOTADO (chegou ao n_maximo sem liberar: decide ele).
    Com o G4 aprovado (Wilson >= 0,80), n = 20 só libera com ZERO falhas; por isso o alvo não é um número fixo de execuções."""
    n = n_do_prompt(cont, limites)
    if n >= limites["n_alvo"] and notebook_gates.g4_taxa(cont["conferidas"], n)["liberar"]:  # n >= n_alvo >= mínimo do G4 (validado)
        return "LIBERADO"
    return "ESGOTADO" if n >= limites["n_maximo"] else "PRECISA"


def _parar(motivo, **extra):
    return {"acao": "PARAR", "motivo": motivo, **extra}


def _esperar(motivo, **extra):
    return {"acao": "ESPERAR", "motivo": motivo, **extra}


def proximo_eng_id(usados) -> str | None:
    vistos = set()
    for u in usados:
        m = _ENG.match(u) if isinstance(u, str) else None
        if m:
            vistos.add(int(m.group(1)))
    for n in range(FAIXA_IDS[0], FAIXA_IDS[1] + 1):
        if n not in vistos:
            return f"eng-{n}"
    return None


def decidir(execucoes, limites, agora, *, parada_manual: bool = False, eng_ids_usados=()) -> dict:
    """Próxima ação: PARAR (para tudo e avisa o proprietário), ESPERAR (nada agora) ou EXECUTAR (um comando; devolve `prompt` e `eng_id`).
    Ordem das barreiras: parada manual, limites aprovados, grave, desconhecido, paradas de ambiente seguidas, ativação pendente, amostra completa,
    orçamento diário, intervalo mínimo, tentativas por comando, faixa de ids."""
    if parada_manual:
        return _parar("PARADA_MANUAL")
    try:
        lim = validar_limites(limites)
        agora_utc = _hora(agora)
        historico = sorted(list(execucoes), key=lambda e: _hora((e or {}).get("em")))
    except (LimitesInvalidos, ValueError, TypeError, AttributeError):
        return _parar("SEM_LIMITES_APROVADOS_OU_HISTORICO_INVALIDO")
    classes = [classificar(e) for e in historico]
    if "GRAVE" in classes:
        return _parar("GATE_GRAVE")
    if "DESCONHECIDO" in classes:
        return _parar("CODIGO_DESCONHECIDO")
    seguidas = 0
    for c in reversed(classes):
        if c != "AMBIENTE":
            break
        seguidas += 1
    if seguidas >= lim["max_paradas_ambiente_seguidas"]:
        return _parar("PARADAS_DE_AMBIENTE_SEGUIDAS")
    if "PENDENTE" in classes:
        return _esperar("UMA_ATIVACAO_POR_VEZ")
    cont = contabilizar(historico)
    estados = {p: estado_do_prompt(cont[p], lim) for p in PROMPTS}
    esgotados = [p for p in PROMPTS if estados[p] == "ESGOTADO"]
    if esgotados:
        return _parar("NAO_LIBERA_NO_MAXIMO", prompt=esgotados[0])
    faltam = [p for p in PROMPTS if estados[p] == "PRECISA"]
    if not faltam:
        return {"acao": "CONCLUIR", "motivo": "AMOSTRA_COMPLETA"}
    hoje = agora_utc.date()
    do_dia = [e for e in historico if _hora(e["em"]).date() == hoje]
    if len(do_dia) >= lim["max_execucoes_por_dia"]:
        return _esperar("ORCAMENTO_DIARIO")
    if historico:
        ultimo = _hora(historico[-1]["em"])
        if agora_utc < ultimo + timedelta(seconds=lim["intervalo_minimo_segundos"]):
            return _esperar("INTERVALO_MINIMO")
    # tentativas: paradas de ambiente seguidas do MESMO prompt, no fim do histórico daquele prompt
    escolhido = min(faltam, key=lambda p: (n_do_prompt(cont[p], lim), PROMPTS.index(p)))
    do_prompt = [c for c, e in zip(classes, historico) if e.get("prompt") == escolhido]
    tentativas = 0
    for c in reversed(do_prompt):
        if c != "AMBIENTE":
            break
        tentativas += 1
    if tentativas >= lim["max_tentativas_por_comando"]:
        return _parar("TENTATIVAS_ESGOTADAS", prompt=escolhido)
    novo = proximo_eng_id(list(eng_ids_usados) + [e.get("pedido_eng") for e in historico])
    if novo is None:
        return _parar("FAIXA_DE_IDS_ESGOTADA")
    return {"acao": "EXECUTAR", "motivo": "PROXIMO_DA_AMOSTRA", "prompt": escolhido, "eng_id": novo, "tentativa": tentativas + 1}
