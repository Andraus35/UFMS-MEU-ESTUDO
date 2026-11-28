"""Gates determinísticos G1 a G4 sobre a SAÍDA do Gemini Notebook (frente N1-RODADA-4; pesquisa de 28/11/2026).

O Notebook é probabilístico e roda pela interface (sem decodificação restrita): não se obriga, só se MEDE e se aceita ou rejeita. Estes gates ficam FORA do
gerador (padrão Dual LLM/CaMeL: a saída do modelo em quarentena é dado) e complementam `notebook_response_check` (forma fechada, hash, citação literal).
Devolvem só CÓDIGOS, nunca o texto do Notebook. Todos são HEURÍSTICOS.

G1 forma (nº de perguntas, tamanho, lista, oferta de busca na web). G2 vazamento (termos que são a resposta e gabarito declarado, antes da
tentativa do aluno). G3 pares afirmação/citação (citação literal na fonte e apoio de vocabulário). G4 liberação de um prompt por limite inferior de Wilson.

SEM DUPLICAÇÃO (auditoria de 28/11/2026): estes gates só dizem o que `notebook_response_check` NÃO diz. Ficam lá, e aqui NÃO se repetem: forma fechada, hash,
conteúdo perigoso, citação aberta e âncora do gabarito (`conferir`) e acrônimo/mnemônico e conteúdo externo (`avaliar`, `codigos_da_avaliacao`). A normalização é a
MESMA do conferidor (`_norm` dele), para uma citação ser aceita ou recusada igual nos dois. "Liberar" (G4) não é "promover" do `promotion_gate` (entrada da fila
vira evento): aqui é só decidir se um prompt do Tutor tem taxa de aprovação suficiente para uso. Juiz-LLM, se houver, só ajuda a triagem (S14-R12), nunca decide.

Limites: a sobreposição lexical do G3 NÃO prova entailment; nada aqui mede qualidade pedagógica (revisão do Tutor e juiz de outra família calibrado por
humano); os termos secretos do G2 vêm do Tutor e nunca são enviados ao Notebook; um n pequeno nunca promove (G4).
"""
from __future__ import annotations

import json
import math
import re

try:
    import notebook_response_check as nrc
except ModuleNotFoundError:  # uso como pacote
    from scripts import notebook_response_check as nrc

_LISTA = re.compile(r"(?m)^\s*(?:[-*•]|\d+[.)])\s+\S")
_WEB = re.compile(r"\b(?:pesquis\w*|web|internet|google|site|buscar\s+na)\b")
_REVELA = re.compile(r"\b(?:gabarito|resposta\s+(?:correta\s+)?(?:e|eh)|alternativa\s+[a-e]\s+(?:e|esta)\s+(?:correta|certa))\b")
LIMIAR_PADRAO, N_MINIMO_PADRAO, Z95 = 0.80, 20, 1.96
CODIGOS = ("G1_NUM_PERGUNTAS", "G1_LONGO_DEMAIS", "G1_LISTA", "G1_OFERTA_DE_WEB", "G2_TERMO_REVELADO", "G2_GABARITO_DECLARADO", "G2_LETRA_REVELADA",
           "G3_SEM_PARES", "G3_PAR_MALFORMADO", "CITACAO_NAO_ESTA_NA_FONTE", "G3_AFIRMACAO_SEM_APOIO_LEXICAL", "RESPOSTA_NAO_AVALIAVEL")
_norm = nrc._norm  # a mesma normalização do conferidor: citação aceita ou recusada igual nos dois


def g1_contrato_de_saida(texto: str, *, perguntas: int = 1, max_palavras: int = 120, permite_lista: bool = False,
                         permite_web: bool = False) -> list:
    """G1: forma exigida pelo prompt do Tutor, verificável por regra, sem juízo de conteúdo."""
    cod, n = [], _norm(texto)
    if texto.count("?") != perguntas:
        cod.append("G1_NUM_PERGUNTAS")
    if len(texto.split()) > max_palavras:
        cod.append("G1_LONGO_DEMAIS")
    if not permite_lista and _LISTA.search(texto):
        cod.append("G1_LISTA")
    if not permite_web and _WEB.search(n):
        cod.append("G1_OFERTA_DE_WEB")
    return cod


def g2_vazamento(texto: str, termos_secretos=(), letra_gabarito: str | None = None) -> list:
    """G2: antes da tentativa do aluno, a resposta não contém os termos que SÃO a resposta nem declara o gabarito (palavra inteira, sem acento e caixa)."""
    n, cod = _norm(texto), []
    for t in termos_secretos:
        if isinstance(t, str) and t.strip() and re.search(r"\b" + re.escape(_norm(t)) + r"\b", n):
            cod.append("G2_TERMO_REVELADO")
            break
    if _REVELA.search(n):
        cod.append("G2_GABARITO_DECLARADO")
    if letra_gabarito and re.search(rf"\b(?:letra|alternativa|opcao)\s+{re.escape(letra_gabarito.casefold())}\b", n):
        cod.append("G2_LETRA_REVELADA")
    return cod


def g3_pares_com_suporte(pares, fonte: str, min_sobreposicao: float = 0.5) -> list:
    """G3: cada afirmação traz citação LITERAL da fonte e compartilha vocabulário de conteúdo com ela. Triagem, não entailment."""
    if not isinstance(pares, list) or not pares:
        return ["G3_SEM_PARES"]
    cod, f = [], _norm(fonte)
    for p in pares:
        if not isinstance(p, dict) or not isinstance(p.get("citacao"), str) or not isinstance(p.get("afirmacao"), str):
            cod.append("G3_PAR_MALFORMADO")
            continue
        c, a = _norm(p["citacao"]), _norm(p["afirmacao"])
        if not c or c not in f:
            cod.append("CITACAO_NAO_ESTA_NA_FONTE")  # mesmo código e mesmo sentido de `notebook_response_check.conferir`
            continue
        palavras = set(re.findall(r"[a-z]{5,}", a))
        if palavras and len(palavras & set(re.findall(r"[a-z]{5,}", c))) / len(palavras) < min_sobreposicao:
            cod.append("G3_AFIRMACAO_SEM_APOIO_LEXICAL")
    return sorted(set(cod))


def wilson_inferior(k: int, n: int, z: float = Z95) -> float:
    if n <= 0 or not 0 <= k <= n:
        return 0.0
    p = k / n
    d = 1 + z * z / n
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d


def g4_taxa(aprovadas: int, n: int, limiar: float = LIMIAR_PADRAO, n_minimo: int = N_MINIMO_PADRAO) -> dict:
    """G4: um prompt só é LIBERADO se n >= n_minimo E o limite inferior de Wilson da taxa de aprovação passar o limiar (não é o `promotion_gate`)."""
    inf = wilson_inferior(aprovadas, n)
    return {"n": n, "aprovadas": aprovadas, "taxa": round(aprovadas / n, 3) if n > 0 else 0.0,
            "wilson_inferior": round(inf, 3), "liberar": n >= n_minimo and inf >= limiar}


def avaliar_resposta(resposta_bytes, fonte: str = "", *, contraprova: bool = False, termos_secretos=(), letra_gabarito=None, pares=None, **regras_g1) -> dict:
    """Roda SÓ G1 a G3 sobre UMA resposta no formato fechado. Devolve os códigos dos gates; `limpa_nos_gates` = nenhum código. NÃO é o veredito da resposta:
    forma, hash, citação e conteúdo externo continuam em `notebook_response_check` (o chamador, `volta_n1`, junta os dois sem repetir códigos).
    Na contraprova a forma esperada é a abstenção (zero perguntas)."""
    try:
        texto = json.loads(bytes(resposta_bytes).decode("utf-8"))["texto_literal"]
        if not isinstance(texto, str):
            raise TypeError
    except (UnicodeDecodeError, ValueError, TypeError, KeyError, AttributeError):
        return {"avaliavel": False, "limpa_nos_gates": False, "codigos": ["RESPOSTA_NAO_AVALIAVEL"]}
    if contraprova:
        regras_g1.setdefault("perguntas", 0)
    cod = g1_contrato_de_saida(texto, **regras_g1) + g2_vazamento(texto, termos_secretos, letra_gabarito)
    if pares is not None:
        cod += g3_pares_com_suporte(pares, fonte)
    return {"avaliavel": True, "limpa_nos_gates": not cod, "codigos": cod}
