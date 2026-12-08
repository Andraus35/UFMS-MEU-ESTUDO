#!/usr/bin/env python3
"""N1X-PDF (E136, micro tarefa 3): fila de rodadas por dispositivo de uma norma, com medição.

Para cada dispositivo (um artigo ou parágrafo de uma frase, até ~400 caracteres, sem `;` nem `:`) monta UMA rodada N1X no formato provado (uma pergunta de recuperação, método, exigência e
formato idênticos ao modelo do Tutor), publica no `entrada`, abre a campainha, espera a resposta da Zapia e a confere por código. Falha (parada, sem citação, recusa) gera nova tentativa com
prefixo novo até o limite; o relatório traz a taxa de sucesso por dispositivo e por rodada. As operações externas entram por um EXECUTOR injetado (testável sem rede). Só imprime e grava onde mandam.

Limites declarados: a escolha de quais dispositivos são mais cobrados NÃO está aqui (o Tutor ou o proprietário decide; `--listar` só mostra os candidatos que cabem no formato); o filtro de resposta
que revela o gabarito (G2) fica fraco sem `termos_secretos`, que esta fila não inventa; a resposta do Notebook é dado não confiável e o Tutor a revisa antes de qualquer uso.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import n1x_normas_prep as prep  # noqa: E402
import notebook_prompt_validator as npv  # noqa: E402
import notebook_response_check as nrc  # noqa: E402

MAX_CHARS = 380  # sob o MAX_CITACAO (400) do conferidor
MIN_CHARS = 90
MODELO = {"arquivo": "config/propostas_tutor_pte12.json", "nome": "n1-fonte.json"}
PRIMEIRO_ID_MINIMO = 9100
_ART = r"Art\. \d+(?:º|\.)?(?:-[A-Z])?"  # do art. 10 em diante a norma escreve "Art. 10." sem o ordinal
_PAR = r"§ \d+º?(?:-[A-Z])?"
_ROTULO = re.compile(rf"^({_ART}|{_PAR})(?=[ .])")
_FIM = re.compile(rf" (?:{_ART}|{_PAR}|Parágrafo único|CAPÍTULO|TÍTULO|Seção|SEÇÃO|ANEXO)(?=[ .])")
_PREFIXO = re.compile(r"^n1[a-z0-9]{2,3}$")


def preparar_texto(bruto: str) -> str:
    """Texto da norma em uma linha só (a colagem no Notebook não aceita quebras de linha)."""
    return prep.linha_unica(prep.limpar_texto(bruto)).strip()


def candidatos(texto: str, max_chars: int = MAX_CHARS) -> list:
    """Dispositivos que cabem no formato: rótulo (com o artigo, nos parágrafos), texto, caracteres. Só caput ou parágrafo de até `max_chars`, no máximo 2 'frases' pela contagem do conferidor
    (`;` e `:` contam), sem revogados. Só o anexo da norma (o que vem depois de ' ANEXO ', quando existe), nunca a resolução que a aprova."""
    anexo = texto.find(" ANEXO ")
    if anexo >= 0:
        texto = texto[anexo:]
    saida, artigo = [], None
    for m in re.finditer(rf"(?:(?<= )|^)(?:{_ART}|{_PAR})[ .] ?", texto):
        resto = texto[m.start():]
        rot = _ROTULO.match(resto)
        if not rot:
            continue
        if rot.group(1).startswith("Art."):
            artigo = rot.group(1).rstrip(".")
        fim = _FIM.search(resto, 6)
        t = (resto[:fim.start()] if fim else resto[:max_chars + 1]).strip()
        if not MIN_CHARS <= len(t) <= max_chars or "evogad" in t or ";" in t or ":" in t:
            continue
        if len(nrc._FRASE.findall(t + " ")) > 2 or not t.endswith("."):
            continue
        rotulo = rot.group(1).rstrip(".") if rot.group(1).startswith("Art.") or not artigo else f"{artigo}, {rot.group(1)}"
        if any(x["texto"] == t for x in saida):
            continue  # o mesmo texto citado de novo (referências a um artigo) não vira dois dispositivos
        saida.append({"rotulo": rotulo, "texto": t, "caracteres": len(t)})
    return saida


# Heurística de PROVÁVEL cobrança em prova de legislação (INFERÊNCIA do orquestrador, não dado de banca): números, prazos e mandatos, vedações e deveres, composição e competência de órgãos,
# exceções e permissões. Não há dado FAPEC para as normas da UFMS (eng-0055 traz só leis federais); o Tutor revisa e pode reordenar.
CRITERIOS = (("numero_prazo_mandato", r"\b(?:\d+|um|dois|três|quatro|cinco|seis|dez|trinta|sessenta|noventa)\b[^.]{0,25}\b(?:anos?|dias?|meses|horas?|%|por cento)\b|dois terços|maioria|quórum|recondução|mandato", 4),
             ("vedacao_obrigacao", r"\bvedad[oa]s?\b|\bé vedado\b|\bdeverá\b|\bdeve\b|\bobrigat", 2),
             ("composicao_competencia_orgao", r"\b(?:compete|competência|composição|integr|presidid|Reitor|Vice-Reitor|Conselho|Pró-Reitor|Colegiado)", 3),
             ("lista_ou_enumeracao", r"\b(?:,[^,]{3,40}){3,}\se\s", 1),
             ("excecao_ou_permissao", r"\bsalvo\b|\bexceto\b|\bpoder[áa]\b|\bpermitid|\bfacultad", 2))


def pontuar(cands: list) -> list:
    """Cópia dos candidatos com `score` e `criterios`, do mais ao menos provável (empate: ordem do rótulo). Determinística."""
    out = []
    for c in cands:
        crit = [(n, w) for n, rx, w in CRITERIOS if re.search(rx, c["texto"], re.I)]
        out.append({**c, "score": sum(w for _, w in crit), "criterios": [n for n, _ in crit]})
    return sorted(out, key=lambda c: (-c["score"], c["rotulo"]))


def prompt_do_dispositivo(norma: str, rotulo: str, modelo_prompt: dict) -> dict:
    """Tópico e lacuna do orquestrador; método, exigência e formato idênticos ao modelo do Tutor. Falha fechada se o validador recusar."""
    pr = {"topico": f"{norma}: {rotulo}", "lacuna": f"Lembrar, apenas pela redação literal do trecho enviado, o que o {rotulo} dispõe.",
          **{c: modelo_prompt[c] for c in prep.CAMPOS_DO_MODELO}}
    r = npv.validar(pr)
    if not r.ok:
        raise ValueError("o validador recusou o prompt do dispositivo: " + str(r.codigo))
    return pr


def item_do_dispositivo(nome: str, norma: str, rotulo: str, modelo_prompt: dict) -> dict:
    pr = prompt_do_dispositivo(norma, rotulo, modelo_prompt)
    return {"nome": nome, "descricao": f"{norma}, {rotulo} (fila)", "autoria": prep.AUTORIA_DERIVADA, "modelo_do_tutor": MODELO, "prompt": pr,
            "termos_secretos": [], "sha256_texto": npv.hash_agrupado(npv.validar(pr).texto)}


def proximo_prefixo(usados) -> str:
    """Primeiro prefixo `n1xx` livre (xx = duas letras, aa a zz). Levanta ValueError se acabarem."""
    usados = set(usados)
    for a in "abcdefghijklmnopqrstuvwxyz":
        for b in "abcdefghijklmnopqrstuvwxyz":
            if "n1" + a + b not in usados:
                return "n1" + a + b
    raise ValueError("prefixos esgotados")


def proximo_id(ids_usados) -> int:
    """Próximo id eng-9NNN, nunca abaixo de 9100 e nunca repetido."""
    nums = [int(i[4:]) for i in ids_usados if isinstance(i, str) and re.fullmatch(r"eng-9[0-9]{3}", i)]
    return max([PRIMEIRO_ID_MINIMO - 1] + nums) + 1


class Executor:
    """Operações externas da fila. A implementação real (git + gh) fica em `ExecutorReal`; os testes usam uma falsa."""

    def usados(self):  # -> (prefixos, ids)
        raise NotImplementedError

    def publicar(self, prefixo: str, kit: dict) -> None:
        raise NotImplementedError

    def abrir_campainha(self, prefixo: str, eng_id: str) -> None:
        raise NotImplementedError

    def esperar_e_conferir(self, prefixo: str) -> dict:
        """Devolve `{veredito, conferencia, codigo_parada, estado}` do item `<prefixo>-fonte.json` ou `{"sem_resposta": True}`."""
        raise NotImplementedError


class ExecutorReal(Executor):
    """git + gh sobre um clone do `entrada` (escrita em `main`, como as rodadas manuais desta sessão). Só roda com `--efetivar`."""

    REPO = "Andraus35/ufms-meu-estudo-entrada"

    def __init__(self, clone: Path, espera_s: int = 600, passo_s: int = 10):
        self.clone, self.espera_s, self.passo_s = Path(clone), espera_s, passo_s

    def _run(self, *args, cwd=None, entrada=None) -> str:
        import subprocess
        r = subprocess.run(args, cwd=cwd or self.clone, capture_output=True, text=True, input=entrada, timeout=120)
        if r.returncode != 0:
            raise RuntimeError(f"{args[0]} {args[1] if len(args) > 1 else ''} falhou: {r.stderr.strip()[:200]}")
        return r.stdout

    def _atualizar(self):
        self._run("git", "fetch", "-q", "--depth=1", "origin", "main")
        self._run("git", "reset", "-q", "--hard", "origin/main")

    def usados(self):
        self._atualizar()
        prefixos = {m.group(1) for p in (self.clone / "comandos" / "validados").glob("n1*-fonte.json") if (m := re.fullmatch(r"(n1[a-z0-9]{1,3})-fonte\.json", p.name))}
        prefixos |= {p.name for p in (self.clone / "comandos" / "engenharia" / "n1x").glob("n1*") if p.is_dir()}
        ids = []
        for f in (self.clone / "comandos" / "engenharia" / "n1x").glob("*/ids.json"):
            try:
                ids += [v for v in json.loads(f.read_text(encoding="utf-8")).values() if isinstance(v, str)]
            except (OSError, ValueError, AttributeError):
                pass
        return prefixos, ids

    def publicar(self, prefixo, kit):
        import hashlib
        self._atualizar()
        c = self.clone / "comandos"
        pasta = c / "engenharia" / "n1x" / prefixo
        pasta.mkdir(parents=True, exist_ok=True)
        arqs = {c / "validados" / kit["nome"]: kit["comando_bytes"], c / "recibos" / kit["nome"]: kit["recibo_bytes"], c / "fontes" / (prefixo + ".txt"): kit["fonte_bytes"],
                pasta / "meta.json": json.dumps(kit["meta"], ensure_ascii=False, indent=2, sort_keys=True).encode(), pasta / "ids.json": json.dumps(kit["ids"], indent=2, sort_keys=True).encode(),
                pasta / "fontes.json": json.dumps(kit["fontes"], indent=2, sort_keys=True).encode()}
        for caminho, dados in arqs.items():
            caminho.write_bytes(dados)
        self._run("git", "add", "-A")
        self._run("git", "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m", f"N1X {prefixo}: fila por dispositivo")
        self._run("git", "push", "-q", "origin", "HEAD:main")
        for caminho, dados in arqs.items():  # leitura de volta: bytes iguais, pelo GitHub
            rel = caminho.relative_to(self.clone).as_posix()
            lido = self._run("gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/{self.REPO}/contents/{rel}").encode()
            if hashlib.sha256(lido).hexdigest() != hashlib.sha256(dados).hexdigest() and lido.rstrip(b"\n") != dados.rstrip(b"\n"):
                raise RuntimeError("leitura de volta diverge: " + rel)

    def abrir_campainha(self, prefixo, eng_id):
        import canal_n1x
        self._run("gh", "api", "-X", "POST", f"repos/{self.REPO}/issues", "-f", "title=" + canal_n1x.campainha(prefixo + "-fonte", eng_id))

    def esperar_e_conferir(self, prefixo):
        import time
        import canal_n1x
        import subprocess
        alvo = f"repos/{self.REPO}/contents/comandos/respostas/{prefixo}-fonte.json"
        for _ in range(max(1, self.espera_s // self.passo_s)):
            if subprocess.run(["gh", "api", alvo, "--jq", ".sha"], capture_output=True, text=True, timeout=60).returncode == 0:
                break
            time.sleep(self.passo_s)
        else:
            return {"sem_resposta": True}
        self._atualizar()
        r = canal_n1x.conferir_rodada(self.clone, prefixo)
        i = r["itens"].get(prefixo + "-fonte.json", {})
        return {"veredito": r["veredito"], "estado": i.get("estado"), "conferencia": i.get("conferencia"), "codigo_parada": i.get("codigo_parada")}


def _sucesso(r: dict) -> bool:
    return r.get("veredito") == "PRONTO_PARA_O_TUTOR" and r.get("estado") == "CONFERIDA"


def rodar(dispositivos: list, executor: Executor, modelo_prompt: dict, agora, tentativas: int = 2) -> dict:
    """Roda um dispositivo por vez. `dispositivos`: `[{"norma", "rotulo", "texto"}]`. Cada falha (até `tentativas`) usa prefixo e id novos. Devolve o relatório."""
    if not isinstance(tentativas, int) or isinstance(tentativas, bool) or not 1 <= tentativas <= 3:
        raise ValueError("tentativas fora de 1..3")
    linhas = []
    for d in dispositivos:
        feitas = []
        for _ in range(tentativas):
            prefixos, ids = executor.usados()
            p = proximo_prefixo(prefixos)
            n = proximo_id(ids)
            item = item_do_dispositivo(p + "-fonte.json", d["norma"], d["rotulo"], modelo_prompt)
            kit = prep.montar(item, d["texto"] + "\n", None, agora, n)
            executor.publicar(p, kit)
            executor.abrir_campainha(p, f"eng-{n}")
            r = executor.esperar_e_conferir(p)
            feitas.append({"prefixo": p, "eng_id": f"eng-{n}", "veredito": r.get("veredito"), "conferencia": r.get("conferencia"), "codigo_parada": r.get("codigo_parada"),
                           "sem_resposta": bool(r.get("sem_resposta")), "sucesso": _sucesso(r)})
            if feitas[-1]["sucesso"]:
                break
            if r.get("sem_resposta"):
                break  # sem resposta não se repete às cegas: o hook pode estar parado
        linhas.append({"norma": d["norma"], "rotulo": d["rotulo"], "tentativas": feitas, "sucesso": bool(feitas and feitas[-1]["sucesso"])})
    rodadas = [t for l in linhas for t in l["tentativas"]]
    return {"dispositivos": linhas, "resumo": {"dispositivos": len(linhas), "dispositivos_com_sucesso": sum(l["sucesso"] for l in linhas), "rodadas": len(rodadas),
                                               "rodadas_com_sucesso": sum(t["sucesso"] for t in rodadas)}}


def _rodar_cli(a) -> int:
    from datetime import datetime, timezone
    try:
        if not a.texto or not a.entrada:
            raise ValueError("--texto e --entrada são obrigatórios com --rodar")
        pedidos = json.loads(Path(a.rodar).read_text(encoding="utf-8"))
        cs = {c["rotulo"]: c for c in candidatos(preparar_texto(Path(a.texto).read_text(encoding="utf-8")))}
        disp = []
        for p in pedidos:
            c = cs.get(p["rotulo"])
            if c is None:
                raise ValueError(f"dispositivo fora dos candidatos do formato: {p.get('rotulo')}")
            disp.append({"norma": p["norma"], "rotulo": c["rotulo"], "texto": c["texto"]})
        modelo = next(x for x in json.loads((ROOT / MODELO["arquivo"]).read_text(encoding="utf-8"))["itens"] if x["nome"] == MODELO["nome"])["prompt"]
        if not a.efetivar:
            print(json.dumps({"faria": [{"norma": d["norma"], "rotulo": d["rotulo"], "caracteres": len(d["texto"])} for d in disp], "tentativas": a.tentativas}, ensure_ascii=False, indent=1))
            return 0
        rel = rodar(disp, ExecutorReal(a.entrada), modelo, datetime.now(timezone.utc), a.tentativas)
    except (ValueError, KeyError, OSError, StopIteration, RuntimeError) as exc:
        print("RECUSADO: " + str(exc), file=sys.stderr)
        return 2
    if a.saida:
        Path(a.saida).write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(rel["resumo"], ensure_ascii=False))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--listar", action="store_true", help="lista os dispositivos candidatos de um texto de norma (exige --texto)")
    ap.add_argument("--texto", help="texto extraído da norma (UTF-8)")
    ap.add_argument("--limite", type=int, default=40)
    ap.add_argument("--ranquear", action="store_true", help="com --listar: ordena os candidatos pela heurística de provável cobrança (inferência)")
    ap.add_argument("--rodar", help="arquivo JSON com a lista [{norma, rotulo}] a rodar, tirada dos candidatos de --texto (exige --texto, --entrada e --efetivar)")
    ap.add_argument("--entrada", help="clone local do repositório entrada")
    ap.add_argument("--efetivar", action="store_true", help="sem isto, --rodar só imprime o que faria")
    ap.add_argument("--tentativas", type=int, default=2)
    ap.add_argument("--saida", help="onde gravar o relatório JSON da fila")
    a = ap.parse_args(argv)
    if a.rodar:
        return _rodar_cli(a)
    if not a.listar or not a.texto:
        ap.print_help()
        return 2
    try:
        cs = candidatos(preparar_texto(Path(a.texto).read_text(encoding="utf-8")))
    except OSError as exc:
        print("RECUSADO: " + str(exc), file=sys.stderr)
        return 2
    cs = pontuar(cs) if a.ranquear else cs
    print(json.dumps({"candidatos": len(cs), "itens": cs[:a.limite]}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
