#!/usr/bin/env python3
"""retificacao_edital: a retificação nº 168 do edital como FONTE SEPARADA, verificável, sem alterar o edital canônico (PP-11, E72).

`edital/retificacoes/RET-168/pNN.txt` guarda o texto literal de cada página do PDF oficial (pdftotext -layout) e `edital/retificacoes/manifest.json` registra: hash dos bytes do PDF
baixado, hash de cada página, cada EFEITO (item, "onde se lê", "leia-se", página, trechos LITERAIS), se o texto antigo consta no edital canônico do repositório e se o consolidado
oficial traz o texto novo. O edital canônico (`EDITAL_UFMS_152_2026.md`, `edital/chunks/`) e `edital/fontes_oficiais.json` NÃO são alterados: retificações são fontes separadas
(`edital/INDEX.md`) e a adoção normativa passa por revisão humana (`amendment_policy`).

  --montar --pdf-retificacao F --pdf-consolidado F   gera páginas e manifesto a partir dos PDFs oficiais baixados (precisa de `pdftotext`; sobrescreve só edital/retificacoes/)
  --check                                            verifica offline o que está gravado (padrão do CI e dos testes)

Limites: o hash prova os bytes que o portal serviu ao baixar, NÃO que sejam os bytes oficiais; o cotejo com o consolidado é por trechos dos efeitos, NÃO um diff completo.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = "edital/retificacoes"
ID = "RET-168"
CANONICO = "EDITAL_UFMS_152_2026.md"
URL_RET = "https://concurso.fundacaofapec.org.br/arquivo.php?file=edital/1/22/387ac1caae5d4fd9f3959ee3af605b1a.pdf"
URL_CONS = "https://concurso.fundacaofapec.org.br/arquivo.php?file=edital/1/22/3e2d0c56d1f936e1dfd8b27a79ffcaa8.pdf"
FONTE = {"emissor": "UFMS/PROGEP (Comissão de Concurso Público), publicado pela FAPEC", "titulo": "Edital PROGEP/UFMS nº 168, de 17 de novembro de 2026: retificação do Edital nº 152",
         "publicado_em": "2026-11-17", "pagina_da_listagem": "https://portal.concurso.fundacaofapec.org.br/edital/ver/22",
         "alvo": "Edital PROGEP/UFMS nº 152, de 29 de outubro de 2026 (EDITAL_UFMS_152_2026.md, hash original no fontes_oficiais.json)"}
# Cada efeito: trechos LITERAIS (conferidos sem espaços) na página indicada do PDF da retificação; `afeta_estudo` = muda o que se estuda ou a classificação.
EFEITOS = [
    {"id": "E1", "item": "2.2 (acrescenta 2.2.1 a 2.2.3)", "pagina": 1, "afeta_estudo": False, "onde_se_le": None,
     "leia_se": "2.2.1. Serão admitidos cursos de especialização em áreas correlatas"},
    {"id": "E2", "item": "6.4.1 (laudo médico: prazo de emissão)", "pagina": 2, "afeta_estudo": False, "onde_se_le": None,
     "leia_se": "fica dispensada a exigência relativa ao prazo de emissão do laudo médico"},
    {"id": "E3", "item": "10.4 (critérios de desempate)", "pagina": 2, "afeta_estudo": True, "onde_se_le": "g) tiver maior idade.",
     "leia_se": "b) comprovar o efetivo exercício da função de jurado, nos termos da legislação aplicável;", "leia_se_2": "h) tiver maior idade."},
    {"id": "E4", "item": "Anexo III (formação exigida: códigos 509, 510, 511, 513, 514, 522, 524 a 526)", "pagina": 3, "afeta_estudo": False, "onde_se_le": None,
     "leia_se": "Relações Públicas, Comunicação Organizacional, Comunicação Digital, Produção Audiovisual, Design ou Gestão de Mídias Sociais Digitais"},
    {"id": "E5", "item": "Anexo V (Legislação, Conhecimentos Gerais, todos os cargos: Código de Conduta Ética)", "pagina": 4, "afeta_estudo": True,
     "onde_se_le": "Código de Ética Profissional dos Servidores da UFMS (Resolução nº 426-Coun/UFMS",
     "leia_se": "Código de Conduta Ética dos Servidores da Fundação Universidade Federal de Mato Grosso do Sul (Resolução nº 496-COUN/UFMS"},
    {"id": "E6", "item": "Anexo VI, 1.21 (documentação PcD: prazo do laudo)", "pagina": 5, "afeta_estudo": False, "onde_se_le": None,
     "leia_se": "emissão do laudo médico, mantidos os demais requisitos documentais"},
    {"id": "E7", "item": "Anexo VI, 2.2 alínea b (laudos por telemedicina)", "pagina": 5, "afeta_estudo": False,
     "onde_se_le": "Não serão aceitos laudos médicos emitidos via teleatendimento/telemedicina",
     "leia_se": "Serão aceitos laudos médicos emitidos por meio de teleatendimento ou telemedicina"},
    {"id": "E8", "item": "Anexo II (cronograma da isenção da taxa)", "pagina": 5, "afeta_estudo": False, "onde_se_le": "Período para solicitar isenção do pagamento da taxa de inscrição",
     "leia_se": "Reabertura do período para solicitar isenção do pagamento da taxa de"},
]


def norm(s):
    """Compara sem espaços, quebras de linha nem hifenização de fim de linha."""
    return re.sub(r"\s+", "", s or "").replace("­", "")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def paginas(txt):
    return [p for p in txt.split("\f") if p.strip()]


def cotejar(paginas_txt, canonico, consolidado):
    out = []
    for e in EFEITOS:
        pg = norm(paginas_txt[e["pagina"] - 1])
        r = {"id": e["id"], "item": e["item"], "pagina": e["pagina"], "afeta_estudo": e["afeta_estudo"], "onde_se_le": e["onde_se_le"], "leia_se": e["leia_se"],
             "trecho_leia_se_na_pagina": norm(e["leia_se"]) in pg, "trecho_onde_se_le_na_pagina": (norm(e["onde_se_le"]) in pg) if e["onde_se_le"] else None,
             "texto_antigo_no_canonico": (norm(e["onde_se_le"]) in norm(canonico)) if e["onde_se_le"] else None,
             "texto_novo_no_canonico": norm(e["leia_se"]) in norm(canonico),
             "texto_novo_no_consolidado": (norm(e["leia_se"]) in norm(consolidado)) if consolidado is not None else None}
        if e.get("leia_se_2"):
            r["leia_se_2"], r["trecho_leia_se_2_na_pagina"] = e["leia_se_2"], norm(e["leia_se_2"]) in pg
        out.append(r)
    return out


def montar(pdf_ret, pdf_cons, root=ROOT):
    root = Path(root)
    def texto(p):
        r = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            raise RuntimeError("pdftotext falhou: " + r.stderr.strip()[:120])
        return r.stdout
    ret_txt, cons_txt = texto(pdf_ret), texto(pdf_cons)
    pgs = paginas(ret_txt)
    d = root / DIR / ID
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("p*.txt"):
        f.unlink()
    for n, p in enumerate(pgs, 1):
        (d / f"p{n:02d}.txt").write_text(p, encoding="utf-8")
    canon = (root / CANONICO).read_text(encoding="utf-8")
    m = {"schema_version": "1.0", "id": ID, "natureza": "FONTE SEPARADA de retificação, não normativa para o repositório até revisão humana; não altera o edital canônico",
         "fonte": FONTE, "baixado_em": time.strftime("%Y-%m-%d", time.gmtime()), "extracao": "pdftotext -layout (poppler), uma página por arquivo, texto literal",
         "pdf": {"url_arquivo": URL_RET, "bytes": Path(pdf_ret).stat().st_size, "sha256": sha(Path(pdf_ret).read_bytes()), "paginas": len(pgs), "remote_pdf_equivalence": "unverified"},
         "consolidado_oficial": {"url_arquivo": URL_CONS, "rotulo": "EDITAL PROGEP/UFMS Nº 001/2026 - EDITAL DE ABERTURA (CONSOLIDADO COM RETIFICAÇÕES)", "bytes": Path(pdf_cons).stat().st_size,
                                 "sha256": sha(Path(pdf_cons).read_bytes()), "paginas": len(paginas(cons_txt)), "remote_pdf_equivalence": "unverified",
                                 "cotejo": "por trechos dos efeitos; NÃO é um diff completo do consolidado"},
         "paginas": [{"arquivo": f"{DIR}/{ID}/p{n:02d}.txt", "sha256": sha((d / f"p{n:02d}.txt").read_bytes())} for n in range(1, len(pgs) + 1)],
         "efeitos": cotejar(pgs, canon, cons_txt),
         "politica": {"auto_apply": False, "canonico_alterado": False, "revisao_humana_antes_de_adocao_normativa": True,
                      "precedencia_proposta": "onde a retificação diz 'Leia-se', vale o texto novo sobre o canônico; o canônico permanece imutável e a divergência é avisada"}}
    (root / DIR / "manifest.json").write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return m


def verificar(root=ROOT):
    root = Path(root)
    falhas = []
    try:
        m = json.loads((root / DIR / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return [f"manifesto ausente ou inválido ({type(e).__name__})"]
    pol = m.get("politica") or {}
    if pol.get("auto_apply") is not False or pol.get("canonico_alterado") is not False:
        falhas.append("a política exige auto_apply falso e canônico não alterado")
    if (m.get("pdf") or {}).get("remote_pdf_equivalence") != "unverified":
        falhas.append("a equivalência com o PDF oficial remoto não pode ser declarada verificada")
    pgs = []
    for p in m.get("paginas") or []:
        f = root / p["arquivo"]
        try:
            b = f.read_bytes()
        except OSError:
            falhas.append(f"página ausente: {p.get('arquivo')}")
            continue
        if sha(b) != p["sha256"]:
            falhas.append(f"hash da página difere do manifesto: {p['arquivo']}")
        pgs.append(b.decode("utf-8"))
    if len(pgs) != (m.get("pdf") or {}).get("paginas") or not pgs:
        falhas.append("número de páginas gravadas difere do manifesto")
        return falhas
    try:
        canon = (root / CANONICO).read_text(encoding="utf-8")
    except OSError:
        return falhas + [f"{CANONICO} ausente"]
    esperado = cotejar(pgs, canon, None)
    ids = [e["id"] for e in m.get("efeitos") or []]
    if ids != [e["id"] for e in EFEITOS]:
        falhas.append("os efeitos do manifesto diferem dos declarados no script")
        return falhas
    for g, e in zip(m["efeitos"], esperado):
        for campo in ("item", "pagina", "afeta_estudo", "onde_se_le", "leia_se", "trecho_leia_se_na_pagina", "trecho_onde_se_le_na_pagina", "texto_antigo_no_canonico", "texto_novo_no_canonico"):
            if g.get(campo) != e.get(campo):
                falhas.append(f"{g['id']}: campo {campo} do manifesto não confere com o texto gravado e o canônico")
        if not g["trecho_leia_se_na_pagina"] or g["trecho_onde_se_le_na_pagina"] is False or g.get("trecho_leia_se_2_na_pagina") is False:
            falhas.append(f"{g['id']}: trecho literal não consta na página {g['pagina']}")
        if g["texto_novo_no_consolidado"] is not True:
            falhas.append(f"{g['id']}: o texto novo não consta no consolidado oficial cotejado")
        if e["onde_se_le"] and e["texto_antigo_no_canonico"] is not True:  # valores RECALCULADOS agora, não os gravados
            falhas.append(f"{g['id']}: o texto antigo não consta no edital canônico (o manifesto perdeu o vínculo)")
        if e["texto_novo_no_canonico"]:
            falhas.append(f"{g['id']}: o texto novo já consta no canônico: o canônico foi alterado ou o manifesto está velho")
    return falhas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--montar", action="store_true")
    g.add_argument("--check", action="store_true")
    ap.add_argument("--pdf-retificacao")
    ap.add_argument("--pdf-consolidado")
    ap.add_argument("--root", default=str(ROOT))
    a = ap.parse_args(argv)
    try:
        if a.montar:
            if not (a.pdf_retificacao and a.pdf_consolidado):
                raise RuntimeError("informe --pdf-retificacao e --pdf-consolidado")
            m = montar(a.pdf_retificacao, a.pdf_consolidado, a.root)
            print(f"montado: {len(m['paginas'])} páginas, {len(m['efeitos'])} efeitos, pdf sha256 {m['pdf']['sha256'][:16]}…")
            return 0
        falhas = verificar(a.root)
    except (RuntimeError, OSError, subprocess.SubprocessError) as e:
        print("FALHA: " + str(e), file=sys.stderr)
        return 1
    for f in falhas:
        print("FALHA " + f)
    print("RETIFICAÇÃO REPROVADA" if falhas else "RETIFICAÇÃO OK (fonte separada íntegra; canônico intocado)")
    return 2 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
