#!/usr/bin/env python3
"""Qual é o estado do ciclo e qual é o próximo trabalho? Lê só o repositório (sem rede, sem token).

Substitui o prompt de retomada: qualquer sessão executa `python scripts/next_task.py` e obtém
(1) a situação real do PR registrado em `state/WORKFLOW.json`, deduzida do histórico Git;
(2) o próximo item da fila persistida `work_queue` do mesmo arquivo, com o que fazer.

Limite: a detecção de merge procura "(#N)" no assunto dos commits recentes de `origin/main` (ou de `main`; só
sem nenhum dos dois, do HEAD), padrão do squash do GitHub. Commits da branch de trabalho não contam. É prova local forte, não substitui a confirmação autenticada no GitHub quando houver dúvida.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROCEDURE = "docs/especificacoes/README.md"


def _git(root: Path, *args: str) -> str | None:
    try:
        out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout if out.returncode == 0 else None


def _main_refs(root: Path) -> list[str]:
    """Refs de main que existem, em ordem de preferência; HEAD só se nenhuma existir (assunto de commit de branch não é squash)."""
    refs = [r for r in ("refs/remotes/origin/main", "refs/heads/main") if _git(root, "rev-parse", "--verify", "-q", r) is not None]
    return refs or ["HEAD"]


def cycle_status(root: Path, workflow: dict) -> dict:
    active = workflow["active"]
    pr = active.get("pr_number")
    base = {"pr": pr, "tarefa": active.get("task_id"), "branch": active.get("branch")}
    if pr is None:
        return {**base, "estado": "em_andamento", "acao": "Tarefa ativa sem PR: abrir o PR draft da branch registrada."}
    log = None
    for ref in _main_refs(root):
        log = _git(root, "log", "--first-parent", "-n", "60", "--format=%H%x09%s", ref)
        if log is not None:
            break
    if log is None:
        return {**base, "estado": "indeterminado",
                "acao": "Histórico Git indisponível: confirmar no GitHub se o PR registrado foi mesclado."}
    for line in log.splitlines():
        sha, _, subject = line.partition("\t")
        if subject.rstrip().endswith(f"(#{pr})"):
            return {**base, "estado": "encerrado_recibo_pendente", "merge_sha": sha,
                    "acao": (f"O PR #{pr} já foi mesclado em main (merge {sha}). O WORKFLOW ainda o mostra como ativo "
                             "porque o recibo entra no primeiro commit da próxima tarefa: "
                             "`python scripts/record_merge_receipt.py` (veja --help).")}
    head = (_git(root, "rev-parse", "--abbrev-ref", "HEAD") or "").strip()
    return {**base, "estado": "em_andamento",
            "acao": (f"O PR #{pr} não aparece mesclado no histórico de main"
                     + (" (esta é a branch dele)" if head == active.get("branch") else "")
                     + ": continuar nele; confirmar no GitHub antes de assumir outro estado.")}


def queue_status(root: Path, workflow: dict) -> dict:
    queue = workflow.get("work_queue", [])
    ids = [i["id"] for i in queue]
    done = {i["id"] for i in queue if (root / i["deliverable"]).is_file()}
    pending = [i for i in queue if i["id"] not in done]
    liberados = [i for i in pending if all(d in done for d in i.get("depends_on", []))]
    # Um item com `blocking_inputs` não começa (docs/especificacoes/README.md): fica em "bloqueados" até o insumo chegar.
    nxt = next((i for i in liberados if not i.get("blocking_inputs")), None)
    out = {"feitos": [i for i in ids if i in done], "pendentes": [i["id"] for i in pending],
           "bloqueados": [{"id": i["id"], "aguarda": i["blocking_inputs"]} for i in liberados if i.get("blocking_inputs")]}
    if nxt is None:
        out["proximo"] = None
        if not pending:
            out["acao"] = "Fila concluída: definir com o proprietário o próximo item."
        elif out["bloqueados"]:
            out["acao"] = ("Os itens liberados aguardam insumo do proprietário (`bloqueados`): registrar o que falta e parar; "
                           "não começar o item sem o insumo.")
        else:
            out["acao"] = "Itens pendentes com dependências não atendidas: verificar `depends_on`."
        return out
    out["proximo"] = {
        "id": nxt["id"], "titulo": nxt["title"], "tarefa_roadmap": nxt["roadmap_task"],
        "entrega": nxt["deliverable"], "depende_de": nxt.get("depends_on", []),
        "bloqueio_do_proprietario": nxt.get("blocking_inputs", []),
        "insumos_que_melhoram": nxt.get("optional_inputs", []),
        "procedimento": PROCEDURE,
    }
    if nxt["deliverable"].startswith("docs/especificacoes/"):
        out["acao"] = (f"Executar o item {nxt['id']} pelo procedimento de `{PROCEDURE}` "
                       "(pesquisa obrigatória, especificação, gates, PR draft, CI) e parar no pedido de merge ao proprietário.")
    else:  # tarefa de código: sem pesquisa de especificação
        out["acao"] = (f"Implementar o item {nxt['id']} (código em `{nxt['deliverable']}`, testes com contraprovas, gates, "
                       "PR draft, CI) e parar no pedido de merge ao proprietário.")
    return out


def owner_priorities(workflow: dict) -> list:
    """Atos e decisões do proprietário que mais destravam trabalho, em ordem de prioridade (só os pendentes).

    Lista persistente em `state/WORKFLOW.json` (`owner_priorities`); não é fila de engenharia e não cria branch nem PR."""
    itens = workflow.get("owner_priorities") or []
    pendentes = [i for i in itens if isinstance(i, dict) and i.get("estado") == "pendente"]
    return [{"rank": i.get("rank"), "id": i.get("id"), "ato": i.get("ato"), "destrava": i.get("destrava"),
             "depende_de": i.get("depende_de", []), "esforco": i.get("esforco")} for i in sorted(pendentes, key=lambda x: x.get("rank", 0))]


def blocos_status(root: Path, fila: dict, workflow: dict | None = None) -> dict:
    """Projeção dos 5 blocos de `state/BLOCOS.json` (plano aprovado em 30/11/2026): por bloco, quantos itens estão feitos, pendentes e bloqueados e se a entrega de VALIDAÇÃO do bloco
    existe. O bloco só vale como validado com essa entrega; os gates são propostas por evidência. Arquivo ausente ou ilegível: `{}` (não quebra o START)."""
    try:
        dados = json.loads((root / "state/BLOCOS.json").read_text(encoding="utf-8"))
        blocos = sorted(dados["blocos"], key=lambda b: b["ordem"])
    except (OSError, KeyError, TypeError, ValueError):
        return {}
    feitos, pend = set(fila.get("feitos", [])), set(fila.get("pendentes", []))
    bloqueados = {b["id"] for b in fila.get("bloqueados", [])}
    deps = {i["id"]: i.get("depends_on", []) for i in (workflow or {}).get("work_queue", []) if isinstance(i, dict) and "id" in i}
    out, proximo = [], None
    for b in blocos:
        itens = b.get("itens", [])
        validado = (root / b["validacao"]).is_file()
        aberto = [i for i in itens if i in pend]
        livres = [i for i in aberto if i not in bloqueados and all(d in feitos for d in deps.get(i, []))]  # livre = sem bloqueio declarado e com as dependências feitas
        out.append({"id": b["id"], "ordem": b["ordem"], "titulo": b["titulo"], "validado": validado, "itens": len(itens),
                    "pendentes": aberto, "bloqueados": [i for i in aberto if i in bloqueados], "esperando_dependencia": [i for i in aberto if i not in bloqueados and i not in livres], "livres": livres, "gates": len(b.get("gate", [])), "validacao": b["validacao"],
                    "classificacao": {k: (b.get("classificacao") or {}).get(k) for k in ("prioridade", "criticidade", "importancia", "depende_de_blocos")},
                    "planejados": [x.get("id") for x in b.get("planejados", [])],
                    "planejados_livres": [x["id"] for x in b.get("planejados", []) if not x.get("bloqueio") and not x.get("depende_de") and x.get("estado") not in ("entregue", "decidido", "aprovado", "validado")]})  # entregue, decidido e aprovado não são trabalho livre
        if proximo is None and not validado and aberto:
            proximo = b["id"]
    proximo_planejado = next(({"bloco": o["id"], "item": o["planejados_livres"][0]} for o in out if not o["validado"] and o["planejados_livres"]), None)  # item planejado (fora do WORKFLOW) livre do primeiro bloco aberto; promover só com folga (BLOCOS.json: regra_de_promocao)
    return {"ordem_aprovada": dados.get("ordem_aprovada"), "bloco_em_foco": proximo, "proximo_planejado": proximo_planejado, "blocos": out,
            "itens_sem_bloco": sorted(pend - {i for b in blocos for i in b.get("itens", [])}), "feitos_fora_de_bloco_nao_contam": len(feitos)}


def compute(root=ROOT) -> dict:
    root = Path(root)
    workflow = json.loads((root / "state/WORKFLOW.json").read_text(encoding="utf-8"))
    fila = queue_status(root, workflow)
    return {"ciclo": cycle_status(root, workflow), "fila": fila, "blocos": blocos_status(root, fila, workflow),
            "desbloqueios_do_proprietario": owner_priorities(workflow),
            "limite": "Leitura local; confirmar no GitHub autenticado em caso de dúvida (AGENTS.md, regra pós-merge)."}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(ROOT))
    args = ap.parse_args(argv)
    try:
        print(json.dumps(compute(Path(args.root)), ensure_ascii=False, indent=2))
    except (OSError, KeyError, json.JSONDecodeError) as exc:
        print("FALHA: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
