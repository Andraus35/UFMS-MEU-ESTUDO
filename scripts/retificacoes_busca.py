#!/usr/bin/env python3
"""retificacoes_busca: avisa, nos resultados da busca do edital, que o texto encontrado foi RETIFICADO por uma fonte separada (BUSCA-RETIFICACAO, E73).

O edital canônico é imutável e a retificação nº 168 vive em `edital/retificacoes/` (E72). A busca continua devolvendo o trecho canônico; quando esse trecho contém o "onde se lê" de um
efeito da retificação, o resultado ganha `aviso_retificacao` com o efeito, a página da retificação, o texto novo ("leia-se") e o caminho da fonte. Nada é corrigido nem apagado: o aviso
é o que impede o aluno de estudar pelo texto antigo. Só lê; sem rede.
Limite: o aviso casa o "onde se lê" EXATO (sem espaços) no trecho; efeitos que ACRESCENTAM texto (sem "onde se lê": E1, E2, E4, E6) não têm trecho antigo a casar e NÃO geram aviso aqui;
um "onde se lê" partido entre dois chunks não casa em nenhum deles.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFESTO = "edital/retificacoes/manifest.json"
STATUS = "fonte separada; NÃO incorporada ao edital canônico; o texto novo vale onde a retificação diz 'Leia-se' (revisão humana pendente)"


def _norm(s):
    return "".join(str(s).split())


def _manifesto(root):
    return json.loads((Path(root) / MANIFESTO).read_text(encoding="utf-8"))


def avisos_do_texto(texto, root=ROOT):
    """Lista de avisos dos efeitos cujo texto antigo consta em `texto`; `[{"status": "indisponivel"}]` se o manifesto não puder ser lido."""
    try:
        m = _manifesto(root)
    except (OSError, ValueError):
        return [{"status": "indisponivel", "motivo": "edital/retificacoes/manifest.json ilegível: confira se a nº 168 retificou este trecho antes de afirmar"}]
    alvo = _norm(texto)
    out = []
    for e in m.get("efeitos") or []:
        if e.get("onde_se_le") and _norm(e["onde_se_le"]) in alvo:
            out.append({"retificacao": m.get("id"), "efeito": e["id"], "item": e["item"], "pagina_da_retificacao": e["pagina"], "texto_antigo": e["onde_se_le"],
                        "texto_novo": e["leia_se"], "afeta_estudo": e["afeta_estudo"], "fonte": f"edital/retificacoes/{m.get('id')}/p{e['pagina']:02d}.txt", "status": STATUS})
    return out


def anotar(obj, root=ROOT):
    """Percorre o resultado da busca e acrescenta `aviso_retificacao` a todo dict que aponta para um chunk do canônico cujo texto foi retificado."""
    if isinstance(obj, list):
        for x in obj:
            anotar(x, root)
    elif isinstance(obj, dict):
        p = obj.get("path")
        if isinstance(p, str) and p.startswith("edital/chunks/") and p.endswith(".md"):
            try:
                av = avisos_do_texto((Path(root) / p).read_text(encoding="utf-8"), root)
            except OSError:
                av = []
            if av:
                obj["aviso_retificacao"] = av
        for v in obj.values():
            if isinstance(v, (list, dict)):
                anotar(v, root)
    return obj


def aviso_de_pagina(texto_da_pagina, root=ROOT):
    """Texto de aviso (vazio se nada foi retificado) para a rota `--page`, que imprime a página crua."""
    av = [a for a in avisos_do_texto(texto_da_pagina, root) if a.get("efeito")]
    if not av:
        return ""
    return "\n".join(f"[AVISO RETIFICAÇÃO {a['retificacao']} efeito {a['efeito']}: {a['item']}] texto novo: {a['texto_novo']} ({a['fonte']}; {STATUS})" for a in av) + "\n\n"


def resumo(root=ROOT):
    """Efeitos da retificação, para `--retificacoes`."""
    m = _manifesto(root)
    return {"retificacao": m["id"], "status": STATUS, "efeitos": [{k: e[k] for k in ("id", "item", "pagina", "afeta_estudo", "onde_se_le", "leia_se")} for e in m["efeitos"]]}
