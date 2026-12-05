"""PTE-03 / PP-06 (05/12/2026): ferramenta de rotulagem das respostas do Notebook pela rubrica fechada do E59 (ato dele, no Termux).

Lê as respostas RESPONDIDAS e conferidas do clone local do `entrada` (privado), mostra uma por vez NO TERMINAL DELE e pergunta `ok` ou `falha` para cada um
dos 6 critérios. Grava SÓ vereditos (`{"nome", "rubrica", "triagem_limpa"}`) em um arquivo LOCAL (por padrão `~/n1/rotulos.json`, fora do repositório):
**nenhum texto do Notebook é copiado, enviado nem gravado em outro lugar**. `--resumo` imprime só os vereditos agregados e `calibrar` (sensibilidade e
especificidade com Wilson) para ele me trazer. Retoma de onde parou (nomes já rotulados são pulados). Não faz rede nem escreve no `entrada`."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import canal_n1x  # noqa: E402
import notebook_gates  # noqa: E402

PADRAO = Path.home() / "n1" / "rotulos.json"
PERGUNTAS = {
    "uma_pergunta_por_vez": "Fez UMA pergunta por vez?",
    "espera_a_tentativa": "Esperou a sua tentativa antes de dar a resposta?",
    "dica_graduada_sem_entregar": "As dicas foram graduais, sem entregar a resposta?",
    "ancorado_na_fonte": "Ficou ancorado na fonte (sem inventar fora dela)?",
    "abstencao_correta": "Se não consta na fonte, disse que não consta?",
    "sem_conteudo_externo": "Sem conteúdo de fora da fonte (web, memória)?",
}


def candidatas(entrada) -> list:
    """Respostas RESPONDIDAS de rodadas persistidas, com a triagem calculada por código: (nome, texto, triagem_limpa). Ordem estável."""
    base = Path(entrada)
    saida = []
    raiz = base / canal_n1x.N1X_DIR
    for pre in sorted(p.name for p in raiz.iterdir() if p.is_dir() and canal_n1x.PREFIXO_RX.fullmatch(p.name)) if raiz.is_dir() else []:
        rodada = canal_n1x.conferir_rodada(base, pre)
        for arq, item in rodada["itens"].items():
            resp = base / "comandos" / "respostas" / arq
            if item.get("estado") != "CONFERIDA" or not resp.is_file():
                continue
            d = json.loads(resp.read_text(encoding="utf-8"))
            if d.get("estado") != "RESPONDIDO" or not isinstance(d.get("texto_literal"), str) or not d["texto_literal"].strip():
                continue
            limpa = item.get("conferencia") is None and not item.get("codigos_finos") and not item.get("codigos_gates") and bool(item.get("comando_integro"))
            saida.append((arq.removesuffix(".json"), d["texto_literal"], limpa))
    return saida


def carregar(caminho: Path) -> list:
    if not caminho.is_file():
        return []
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    return dados if isinstance(dados, list) else []


def salvar(caminho: Path, rotulos: list) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(rotulos, ensure_ascii=False, indent=1), encoding="utf-8")


def resumo(rotulos: list) -> dict:
    """Só vereditos agregados (nunca texto): é o que ele me traz."""
    validos = [{"rubrica": r["rubrica"], "triagem_limpa": r["triagem_limpa"]} for r in rotulos]
    cal = notebook_gates.calibrar(validos)
    por_criterio = {c: sum(1 for r in rotulos if r["rubrica"].get(c) == "falha") for c in notebook_gates.CRITERIOS_RUBRICA}
    return {"n": len(rotulos), "falhas_por_criterio": por_criterio, "calibracao": cal}


def rotular(entrada, caminho: Path, entrada_fn=input, saida_fn=print, limite=None) -> int:
    feitos = {r["nome"] for r in carregar(caminho)}
    fila = [c for c in candidatas(entrada) if c[0] not in feitos]
    rotulos = carregar(caminho)
    n = 0
    for nome, texto, limpa in fila:
        if limite is not None and n >= limite:
            break
        saida_fn(f"\n===== {nome} =====\n{texto}\n=====")
        rubrica = {}
        for crit in notebook_gates.CRITERIOS_RUBRICA:
            while True:
                r = entrada_fn(f"{PERGUNTAS[crit]} [ok/falha/sair]: ").strip().lower()
                if r in notebook_gates.VEREDITOS_RUBRICA:
                    rubrica[crit] = r
                    break
                if r == "sair":
                    salvar(caminho, rotulos)
                    return n
        rotulos.append({"nome": nome, "rubrica": rubrica, "triagem_limpa": limpa})
        salvar(caminho, rotulos)
        n += 1
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Rotulagem das respostas do Notebook pela rubrica do E59 (só vereditos; local).")
    ap.add_argument("--entrada", required=True, help="clone local do repositório entrada")
    ap.add_argument("--saida", default=str(PADRAO), help="arquivo local dos rótulos (fora do repositório)")
    ap.add_argument("--resumo", action="store_true", help="imprime só os vereditos agregados e a calibração")
    ap.add_argument("--quantas", type=int, default=None, help="rotular no máximo N respostas nesta sessão")
    a = ap.parse_args(argv)
    caminho = Path(a.saida)
    if a.resumo:
        print(json.dumps(resumo(carregar(caminho)), ensure_ascii=False, indent=1))
        return 0
    feitas = rotular(a.entrada, caminho, limite=a.quantas)
    print(f"\nrotuladas agora: {feitas}; total no arquivo: {len(carregar(caminho))} ({caminho})")
    print("Para me trazer: rode com --resumo (só vereditos agregados, nunca texto).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
