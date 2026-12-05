#!/usr/bin/env python3
"""B9B (FLX-B; E118, E125): gates DETERMINÍSTICOS do fluxo de estudo (TEC) e revisão (Gemini Studio). Offline, sem rede, sem escrita, sem Zapia, só dados SINTÉTICOS.

O LLM é livre para raciocinar e propor; **nada do que ele propõe tem efeito sem passar por estes gates, e todos falham fechados**. Reaproveita o que existe: a
projeção `state/CURRENT.json` (`pending_cadernos`, `pending_reviews`), `config/topics.csv`, os filtros de texto (`agent_commands`, `content_filters`) e o padrão 7, 15
e 30 dias (D-11). NÃO altera `delivery_gate.py`, a S10 nem a S14: as emendas aprovadas como PROPOSTA (DEC-FLX-3 e 5) só entram no contrato quando ele mandar; este
módulo é o que o envelope `RECOMENDACAO_REVISAO` e a medição N-of-1 (S18-R9) exigirão quando isso acontecer.

Quatro gates (todos puros; mais a conferência do relato do Estúdio, `formatos_do_relato`):
 1. `calcular_fase`: a fase (ESTUDO, REVISAO ou nenhuma) sai da projeção; o modelo não a escolhe.
 2. `validar_escolha_de_formato`: formato dentro da lista RELATADA como disponível; linha da tabela evidência → formato; fatos que existem na projeção, ou a escolha
    é marcada hipótese. Sem dado (E0) toda escolha é hipótese.
 3. `renderizar_mensagem`: a mensagem sai de campos fechados, renderizada por código; fase igual à calculada; link só de lista fechada; canal só app; texto livre
    curto passa pelos filtros; fatos só de dado existente.
 4. `analisar_medicao`: a conclusão sobre formatos é calculada por código com o n mínimo aprovado por ele; só `INSUFICIENTE` ou `INDICATIVO`, nunca "superior".

LIMITES (honestos): os gates conferem FORMA, PERMISSÃO, existência do fato e contagens; NÃO avaliam a qualidade pedagógica nem provam que a Zapia gere o formato, que o
link abra no app (botão e deep link NÃO verificados) nem que o dado do TEC exista (o contrato não prevê resolução por questão). A medição só vale como INDICATIVA: o
prazo (prova em 17/01/2027) cabe no máximo um ciclo de 30 dias, e tópico, exposição prévia, tempo de estudo e o efeito do próprio teste não são controlados. Resultados
individuais NÃO podem ser gravados (DEC-FLX-2 aberta): a análise só aceita observações com `origem` sintética ou agregada sem dado pessoal."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

try:
    import agent_commands
    import content_filters
except ModuleNotFoundError:  # uso como pacote
    from scripts import agent_commands, content_filters

ROOT = Path(__file__).resolve().parents[1]
LIMITES_ARQUIVO = "config/fluxo_revisao_limites.json"
FASES = ("ESTUDO", "REVISAO")
ORIGENS_ACEITAS = ("sintetico", "agregado_sem_dado_pessoal")
NIVEIS = ("E0", "E1", "E2", "E3", "E4")
_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}")
_CAMPO = re.compile(r"^[a-z_]+(\.[A-Za-z0-9_-]+)?$")
_CHAVES_LIMITES = ("interpretacao_max", "fatos_max", "fato_valor_max", "n_min_topicos_por_formato", "verificacoes_dias", "aprovado_por", "aprovado_em",
                   "formatos_vistos", "links", "proximas_acoes")

# Tabela evidência → formato (E125, seção 6): HIPÓTESES. `exige` = prefixo do campo de fato que sustenta a linha; sem esse fato a escolha é hipótese.
TABELA = {
    "L1": {"sinal": "erro recorrente no mesmo tópico", "exige": "erro_recorrente.", "formatos": ("Cartões didáticos", "Teste"), "evidencia": "S12: recuperação ativa (forte)"},
    "L2": {"sinal": "conceitos que se relacionam", "exige": "estrutura_conceitual.", "formatos": ("Mapa mental",), "evidencia": "nenhuma no repositório"},
    "L3": {"sinal": "muitas definições a consolidar", "exige": "volume_definicoes.", "formatos": ("Relatório", "Resumo em Áudio"), "evidencia": "nenhuma no repositório"},
    "L4": {"sinal": "visão geral antes de revisar", "exige": "visao_geral.", "formatos": ("Infográfico", "Apresentação"), "evidencia": "nenhuma no repositório"},
    "L5": {"sinal": "dependência de formato (FMT, S17-R16)", "exige": "dependencia_formato.", "formatos": ("Resumo em Vídeo", "Mapa mental", "Cartões didáticos", "Relatório"),
           "evidencia": "nenhuma no repositório"},
    "L0": {"sinal": "sem dado (E0)", "exige": None, "formatos": None, "evidencia": "nenhuma: toda escolha é hipótese a testar"},
}


class FluxoErro(ValueError):
    pass


def carregar_limites(root: Path = ROOT) -> dict:
    """Limites APROVADOS por ele. Arquivo ausente, malformado ou sem a aprovação do proprietário: FluxoErro (os gates recusam)."""
    try:
        d = json.loads((Path(root) / LIMITES_ARQUIVO).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise FluxoErro("limites do fluxo ausentes ou ilegíveis")
    if not isinstance(d, dict) or any(k not in d for k in _CHAVES_LIMITES) or d.get("aprovado_por") != "proprietario" or not _ISO.match(str(d.get("aprovado_em"))):
        raise FluxoErro("limites do fluxo sem a aprovação do proprietário")
    for k in ("interpretacao_max", "fatos_max", "fato_valor_max", "n_min_topicos_por_formato"):
        if not isinstance(d[k], int) or isinstance(d[k], bool) or d[k] < 1:
            raise FluxoErro(f"limite inválido: {k}")
    if not (isinstance(d["verificacoes_dias"], list) and d["verificacoes_dias"] and all(isinstance(x, int) and not isinstance(x, bool) and x > 0 for x in d["verificacoes_dias"])):
        raise FluxoErro("limite inválido: verificacoes_dias")
    if not (isinstance(d["links"], dict) and set(d["links"]) == {"TEC", "NOTEBOOK"} and all(isinstance(v, str) and v.startswith("https://") for v in d["links"].values())):
        raise FluxoErro("limite inválido: links")
    if not (isinstance(d["formatos_vistos"], list) and d["formatos_vistos"] and all(isinstance(x, str) and x.strip() for x in d["formatos_vistos"])):
        raise FluxoErro("limite inválido: formatos_vistos")
    return d


def topicos(root: Path = ROOT) -> set:
    with (Path(root) / "config" / "topics.csv").open(encoding="utf-8", newline="") as f:
        return {r["topic_id"] for r in csv.DictReader(f)}


def _data(valor):
    if not isinstance(valor, str) or not _ISO.match(valor):
        raise FluxoErro("data fora do padrão AAAA-MM-DD")
    return datetime.strptime(valor[:10], "%Y-%m-%d").date()


# ---------------------------------------------------------------------------------------------------------------------------------------------------------- 1. fase
def calcular_fase(atual, hoje: date, *, erro_recorrente=None, root: Path = ROOT) -> dict:
    """Fase por CÓDIGO sobre a projeção. REVISAO se há revisão vencida (`pending_reviews[topico] = due_at <= hoje`) ou erro recorrente justificado com fato;
    ESTUDO se há caderno pendente; senão nenhuma fase (não inventa atividade, S14-R15). Revisão vencida tem prioridade sobre caderno pendente (regra MINHA, ajustável:
    a revisão tem prazo; o caderno pendente não vence)."""
    if not isinstance(atual, dict) or not isinstance(atual.get("pending_cadernos"), list) or not isinstance(atual.get("pending_reviews"), dict):
        raise FluxoErro("projeção sem pending_cadernos e pending_reviews")
    if not isinstance(hoje, date) or isinstance(hoje, datetime):
        raise FluxoErro("`hoje` precisa ser uma data")
    validos = topicos(root)
    vencidos = sorted(t for t, due in atual["pending_reviews"].items() if t in validos and _data(due) <= hoje)
    if vencidos:
        return {"fase": "REVISAO", "motivo": "REVISAO_VENCIDA", "topicos": vencidos}
    if erro_recorrente is not None:
        if (isinstance(erro_recorrente, dict) and set(erro_recorrente) == {"topico", "fatos"} and erro_recorrente["topico"] in validos
                and isinstance(erro_recorrente["fatos"], list) and erro_recorrente["fatos"] and _fatos_existem(erro_recorrente["fatos"], atual)):
            return {"fase": "REVISAO", "motivo": "ERRO_RECORRENTE", "topicos": [erro_recorrente["topico"]]}
        raise FluxoErro("erro recorrente sem tópico válido ou sem fato que exista na projeção")
    if atual["pending_cadernos"]:
        return {"fase": "ESTUDO", "motivo": "CADERNO_PENDENTE", "topicos": []}
    return {"fase": None, "motivo": "SEM_ATIVIDADE_PENDENTE", "topicos": []}


# ------------------------------------------------------------------------------------------------------------------------------------------------- fatos e texto
def fatos_da_projecao(atual: dict) -> dict:
    """Campos de fato que EXISTEM na projeção, achatados (campo → valor em texto). Só o que a projeção realmente traz; nada é inventado."""
    f = {"results_count": str(atual.get("results_count")), "evidence_level": str(atual.get("evidence_level"))}
    for t, due in (atual.get("pending_reviews") or {}).items():
        f[f"revisao_vence_em.{t}"] = str(due)
    for chave, valor in (atual.get("fatos_adicionais") or {}).items():  # extensão sintética: projeção futura com mais campos (ex.: erro_recorrente.GER-LEG)
        f[str(chave)] = str(valor)
    return f


def _fatos_existem(fatos, atual) -> bool:
    ok = fatos_da_projecao(atual)
    return all(isinstance(x, dict) and set(x) == {"campo", "valor"} and isinstance(x["campo"], str) and isinstance(x["valor"], str) and ok.get(x["campo"]) == x["valor"] for x in fatos)


def _texto_livre(valor, maximo: int):
    """None se o texto é curto e limpo (mesmos filtros do handoff e da S14-R8); senão o código de recusa. Só o limite de tamanho é o aprovado para este fluxo."""
    if not isinstance(valor, str) or not valor.strip() or valor != valor.strip() or len(valor) > maximo:
        return "TEXTO_INVALIDO"
    if agent_commands.scan_text(valor, html=True) or agent_commands.texto_de_questao(valor):
        return "TEXTO_DE_QUESTAO_OU_DADO_PESSOAL"
    if content_filters.tem_url(valor):
        return "TEXTO_COM_URL"
    if content_filters.instrucao_embutida(valor) or content_filters.mistura_de_scripts(valor):
        return "TEXTO_COM_INSTRUCAO_EMBUTIDA"
    if content_filters.desempenho_individual(valor):
        return "TEXTO_COM_RESULTADO_PESSOAL"
    return None


def _checa_fatos(fatos, limites, atual):
    if not isinstance(fatos, list) or len(fatos) > limites["fatos_max"]:
        return "FATOS_ACIMA_DO_LIMITE"
    for x in fatos:
        if not isinstance(x, dict) or set(x) != {"campo", "valor"} or not isinstance(x["campo"], str) or not _CAMPO.match(x["campo"]) or not isinstance(x["valor"], str):
            return "FATO_MAL_FORMADO"
        if not x["valor"] or len(x["valor"]) > limites["fato_valor_max"] or _texto_livre(x["valor"], limites["fato_valor_max"]):
            return "FATO_VALOR_INVALIDO"
    if not _fatos_existem(fatos, atual):
        return "FATO_INEXISTENTE_NA_PROJECAO"
    return None


# ----------------------------------------------------------------------------------------------------------------------------------------------- 2. escolha de formato
def validar_escolha_de_formato(escolha, *, formatos_disponiveis, atual, root: Path = ROOT) -> tuple:
    """(True, None) ou (False, código). `formatos_disponiveis`: lista RELATADA (e conferida) como disponível no Estúdio, subconjunto dos formatos já vistos."""
    lim = carregar_limites(root)
    if not isinstance(formatos_disponiveis, list) or not formatos_disponiveis or not set(formatos_disponiveis) <= set(lim["formatos_vistos"]):
        return False, "LISTA_DE_FORMATOS_INVALIDA"
    if not isinstance(escolha, dict) or set(escolha) != {"formato", "topico", "linha", "hipotese", "fatos"}:
        return False, "CAMPOS"
    if escolha["formato"] not in formatos_disponiveis:
        return False, "FORMATO_FORA_DA_LISTA_DISPONIVEL"
    if escolha["topico"] not in topicos(root):
        return False, "TOPICO_DESCONHECIDO"
    linha = TABELA.get(escolha["linha"])
    if linha is None or not isinstance(escolha["hipotese"], bool):
        return False, "LINHA_OU_HIPOTESE_INVALIDA"
    if linha["formatos"] is not None and escolha["formato"] not in linha["formatos"]:
        return False, "FORMATO_NAO_ESTA_NA_LINHA"
    erro = _checa_fatos(escolha["fatos"], lim, atual)
    if erro:
        return False, erro
    sustenta = bool(linha["exige"]) and any(x["campo"].startswith(linha["exige"]) for x in escolha["fatos"])
    if not escolha["hipotese"] and not sustenta:
        return False, "SEM_FATO_QUE_SUSTENTE_A_LINHA"  # sem dado a escolha é hipótese a testar (E0: sempre)
    if escolha["hipotese"] and sustenta:
        return False, "HIPOTESE_COM_FATO_QUE_SUSTENTA"  # o rótulo precisa dizer a verdade nos dois sentidos
    return True, None


# ------------------------------------------------------------------------------------------------------------------------------------------------------ 3. mensagem
ROTULOS = {"ESTUDO": "Estudar questões", "REVISAO": "Fazer revisão"}
LINK_DA_FASE = {"ESTUDO": "TEC", "REVISAO": "NOTEBOOK"}


def renderizar_mensagem(msg, *, fase_calculada, atual, formatos_disponiveis=None, root: Path = ROOT) -> dict:
    """Mensagem do app (SÓ app) renderizada por código a partir de campos fechados. Levanta FluxoErro em qualquer violação (falha fechada). Não envia nada."""
    lim = carregar_limites(root)
    campos = {"fase", "topico", "fatos", "interpretacao", "hipotese", "link", "proxima_acao", "canal"} | ({"formato"} if isinstance(msg, dict) and "formato" in msg else set())
    if not isinstance(msg, dict) or set(msg) != campos:
        raise FluxoErro("CAMPOS")
    if msg["canal"] != "app":
        raise FluxoErro("CANAL_DIFERENTE_DE_APP")
    if msg["fase"] not in FASES or msg["fase"] != fase_calculada.get("fase"):
        raise FluxoErro("FASE_DIFERENTE_DA_CALCULADA")
    if msg["link"] != LINK_DA_FASE[msg["fase"]]:
        raise FluxoErro("LINK_NAO_CORRESPONDE_A_FASE")
    if msg["fase"] == "ESTUDO" and "formato" in msg:
        raise FluxoErro("FORMATO_SO_NA_REVISAO")
    if msg["fase"] == "REVISAO":
        if msg.get("formato") not in (formatos_disponiveis or []) or not set(formatos_disponiveis) <= set(lim["formatos_vistos"]):
            raise FluxoErro("FORMATO_FORA_DA_LISTA_DISPONIVEL")
    if msg["topico"] not in topicos(root):
        raise FluxoErro("TOPICO_DESCONHECIDO")
    if msg["proxima_acao"] not in lim["proximas_acoes"]:
        raise FluxoErro("PROXIMA_ACAO_FORA_DA_LISTA")
    erro = _checa_fatos(msg["fatos"], lim, atual)
    if erro:
        raise FluxoErro(erro)
    if not isinstance(msg["hipotese"], bool) or (not msg["fatos"] and not msg["hipotese"]):
        raise FluxoErro("SEM_FATO_A_INTERPRETACAO_E_HIPOTESE")
    erro = _texto_livre(msg["interpretacao"], lim["interpretacao_max"])
    if erro:
        raise FluxoErro("INTERPRETACAO_" + erro)
    quando = "Sessão de estudo (TEC)" if msg["fase"] == "ESTUDO" else "Sessão de revisão (Gemini Studio)"
    linhas = [quando + f" — tópico {msg['topico']}."]
    if msg["fase"] == "REVISAO":
        linhas.append(f"Formato: {msg['formato']}.")
    linhas.append("Fatos registrados: " + ("; ".join(f"{x['campo']} = {x['valor']}" for x in msg["fatos"]) if msg["fatos"] else "nenhum") + ".")
    linhas.append(("Interpretação pedagógica (hipótese a testar): " if msg["hipotese"] else "Interpretação pedagógica: ") + msg["interpretacao"])
    linhas.append(f"{ROTULOS[msg['fase']]}: {lim['links'][msg['link']]}")
    texto = "\n".join(linhas)
    return {"canal": "app", "texto": texto, "sha256": hashlib.sha256(texto.encode("utf-8")).hexdigest(), "link": lim["links"][msg["link"]], "botao": "NAO_VERIFICADO"}


# ------------------------------------------------------------------------------------------------------------------------------- relato do Estúdio (emenda 2 da S10-R13)
# Observado no relato real eng-0023 (05/12/2026, autorrelato): a Zapia usa o rótulo `estudio N` e escreve dois formatos de outro jeito que a lista aprovada. O apelido só vale
# se o destino estiver entre os formatos já vistos (a conferência `valor in vistos` continua depois); nada novo é aceito.
ROTULOS_DE_FORMATO = ("formato", "estudio")  # rótulo normalizado (sem acento, minúsculo)
APELIDOS_DE_FORMATO = {"Apresentação de slides": "Apresentação", "Relatórios": "Relatório"}
def formatos_do_relato(itens, root: Path = ROOT) -> dict:
    """Confere por código o relato da operação `notebook_studio_relatar` (autorrelato da Zapia, dado NÃO confiável). `itens` = lista de {rotulo, valor}. Devolve
    `formatos_disponiveis` (SÓ os valores de itens cujo rótulo começa por "formato" ou "estudio" e que estão entre os formatos já vistos (ou são um dos apelidos conhecidos deles); nada é deduzido nem inventado),
    `formatos_ignorados` (valores de formato fora da lista vista: o Google pode ter acrescentado um e isso vira decisão dele) e `itens_gerados` (valores de itens cujo
    rótulo começa por "item" e que passam nos filtros de texto). Lista vazia de formatos faz a escolha de formato recusar (LISTA_DE_FORMATOS_INVALIDA)."""
    lim = carregar_limites(root)
    if not isinstance(itens, list) or len(itens) > 50:
        raise FluxoErro("relato mal formado")
    vistos, disponiveis, ignorados, gerados, rejeitados = set(lim["formatos_vistos"]), [], [], [], 0
    for it in itens:
        if not isinstance(it, dict) or not isinstance(it.get("rotulo"), str) or not isinstance(it.get("valor"), str):
            raise FluxoErro("item do relato mal formado")
        rotulo, valor = content_filters.normalizar(it["rotulo"]).strip().lower(), it["valor"].strip()
        if rotulo.startswith(ROTULOS_DE_FORMATO):
            valor = APELIDOS_DE_FORMATO.get(valor, valor)
            if valor in vistos:
                if valor not in disponiveis:
                    disponiveis.append(valor)
            elif valor and len(valor) <= 80 and not _texto_livre(valor, 80):
                ignorados.append(valor)
        elif rotulo.startswith("item"):
            if valor and not _texto_livre(valor, 120):
                gerados.append(valor)
            else:
                rejeitados += 1
    return {"formatos_disponiveis": disponiveis, "formatos_ignorados": ignorados, "itens_gerados": gerados, "itens_rejeitados": rejeitados, "autorrelato": True}


# -------------------------------------------------------------------------------------------------------------------------------------------------------- 4. medição
def analisar_medicao(observacoes, *, root: Path = ROOT) -> dict:
    """Análise N-of-1 CALCULADA POR CÓDIGO (S18-R9). Só `INSUFICIENTE` ou `INDICATIVO`, nunca "superior". Observação = {formato, topico, verificacao_dias, acertos, total,
    origem}; um tópico conta para o formato só com TODAS as verificações aprovadas (7 e 15 dias). Origem individual é recusada (DEC-FLX-2 aberta)."""
    lim = carregar_limites(root)
    validos, vistos, chaves = topicos(root), set(lim["formatos_vistos"]), set()
    if not isinstance(observacoes, list) or not observacoes:
        raise FluxoErro("sem observações")
    por = {}
    for o in observacoes:
        if (not isinstance(o, dict) or set(o) != {"formato", "topico", "verificacao_dias", "acertos", "total", "origem"} or o["formato"] not in vistos or o["topico"] not in validos
                or o["verificacao_dias"] not in lim["verificacoes_dias"]):
            raise FluxoErro("observação mal formada")
        if o["origem"] not in ORIGENS_ACEITAS:
            raise FluxoErro("ORIGEM_NAO_ACEITA: resultado individual não pode ser registrado (política de dados; DEC-FLX-2)")
        for k in ("acertos", "total"):
            if not isinstance(o[k], int) or isinstance(o[k], bool) or o[k] < 0:
                raise FluxoErro("contagem inválida")
        if o["total"] == 0 or o["acertos"] > o["total"]:
            raise FluxoErro("contagem incoerente")
        chave = (o["formato"], o["topico"], o["verificacao_dias"])
        if chave in chaves:
            raise FluxoErro("observação repetida")
        chaves.add(chave)
        por.setdefault(o["formato"], {}).setdefault(o["topico"], {})[o["verificacao_dias"]] = (o["acertos"], o["total"])
    formatos, faltam = {}, {}
    for fmt, tops in sorted(por.items()):
        completos = sorted(t for t, v in tops.items() if set(v) == set(lim["verificacoes_dias"]))
        faltam[fmt] = max(0, lim["n_min_topicos_por_formato"] - len(completos))
        agregados = {}
        for d in lim["verificacoes_dias"]:
            a = sum(tops[t][d][0] for t in completos)
            n = sum(tops[t][d][1] for t in completos)
            agregados[str(d)] = {"acertos": a, "total": n}
        formatos[fmt] = {"topicos_completos": completos, "agregado": agregados}
    suficiente = len(formatos) >= 2 and all(v == 0 for v in faltam.values())
    return {"conclusao": "INDICATIVO" if suficiente else "INSUFICIENTE", "formatos": formatos, "topicos_que_faltam_por_formato": faltam,
            "regra": {"n_min_topicos_por_formato": lim["n_min_topicos_por_formato"], "verificacoes_dias": lim["verificacoes_dias"], "formatos_comparados_minimo": 2},
            "avisos": ["INDICATIVO não é prova: tópico, exposição prévia, tempo de estudo e efeito do próprio teste não são controlados",
                       "a prova objetiva (17/01/2027) cabe no máximo um ciclo de 30 dias", "nunca declarar um formato superior"]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="B9B: gates do fluxo estudo/revisão (somente leitura; mostra a fase da projeção real).")
    ap.add_argument("--fase", action="store_true", help="imprime a fase calculada da projeção real (state/CURRENT.json) para a data de hoje (--hoje AAAA-MM-DD)")
    ap.add_argument("--hoje")
    ap.add_argument("--root", default=str(ROOT))
    a = ap.parse_args(argv)
    if not a.fase:
        ap.print_help()
        return 2
    root = Path(a.root)
    try:
        atual = json.loads((root / "state/CURRENT.json").read_text(encoding="utf-8"))
        r = calcular_fase(atual, date.fromisoformat(a.hoje) if a.hoje else date.today(), root=root)
    except (OSError, ValueError) as exc:
        print("FALHA: " + str(exc), file=sys.stderr)
        return 1
    print(json.dumps(r, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
