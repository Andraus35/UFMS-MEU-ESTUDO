"""Ponto de entrada SOMENTE LEITURA para futuros agentes UFMS.

START verificável local, na revisão Git informada por ambiente externo.
Não instala runtime de Tutor/Coach nem intercepta GitHub/Zapia/Calendar.
Quem tiver acesso direto às credenciais pode contornar este ponto de entrada.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

try:
    from bootstrap import run as bootstrap_run
except ModuleNotFoundError:
    from scripts.bootstrap import run as bootstrap_run

try:
    import canal_engenharia as _canal
    import canal_n1x as _n1x
except ModuleNotFoundError:
    from scripts import canal_engenharia as _canal
    from scripts import canal_n1x as _n1x

ROLES = frozenset({"tutor", "coach", "engineer", "auditor"})
ROLE_MODE = {"tutor": "study", "coach": "study",
             "engineer": "engineering", "auditor": "engineering"}
READ_ACTIONS = frozenset({"start", "inspect"})
SHA40 = re.compile(r"^[0-9a-f]{40}$")
# GC-2: de onde veio o SHA confiável. Externas: o orquestrador que controla o cliente ou a CI. "local" (git do próprio checkout) é circular:
# conferir HEAD == SHA então só prova que o checkout é igual ao SHA que ele mesmo informou.
ORIGENS_EXTERNAS = frozenset({"orquestrador", "ci"})
ORIGENS = ORIGENS_EXTERNAS | {"local"}
LIMITE_SHA = {
    "orquestrador": "origem declarada pelo ambiente; o broker não prova que o SHA veio de fora do checkout nem que o orquestrador é confiável",
    "ci": "origem declarada pelo ambiente; o broker não prova que o SHA veio de fora do checkout nem que o orquestrador é confiável",
    "local": "SHA tirado do git do próprio checkout: confirmação circular, só serve a teste local e a engenharia, nunca ao START de produção",
    "nao_declarada": "origem do SHA não declarada: tratar como circular; o START de produção exige origem externa declarada",
}


class StartBlocked(ValueError):
    """O START obrigatório do ponto de entrada controlado não foi satisfeito."""


def _git_command(root, *arguments):
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), *arguments],
            capture_output=True, text=True, check=False, timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise StartBlocked("Git indisponível para conferir o checkout") from exc
    if proc.returncode != 0:
        raise StartBlocked("Checkout Git não verificável")
    return proc.stdout.strip()


def _git_head(root):
    return _git_command(root, "rev-parse", "HEAD")


def _git_clean(root):
    if _git_command(root, "status", "--porcelain", "--untracked-files=all"):
        raise StartBlocked("Checkout alterado; START requer árvore limpa")


def verify_start(root, trusted_head, mode):
    """Lê bytes e checks locais; SHA de confiança deve vir do orquestrador."""
    if not isinstance(trusted_head, str) or not SHA40.fullmatch(trusted_head):
        raise StartBlocked("SHA de confiança ausente ou inválido")
    if mode not in ("study", "engineering"):
        raise StartBlocked("Modo de entrada inválido")
    root = Path(root).resolve()
    if _git_head(root) != trusted_head:
        raise StartBlocked("HEAD do checkout diverge do SHA confiável")
    _git_clean(root)
    try:
        receipt = bootstrap_run(root, mode=mode)
    except (ValueError, KeyError, OSError, json.JSONDecodeError) as exc:
        raise StartBlocked("START local não aprovado: " + str(exc)) from exc
    return {
        "head": trusted_head,
        "mode": mode,
        "files": tuple(receipt["obrigatorios"]),
        "hashes": dict(receipt["sha256_dos_arquivos"]),
        "task": receipt.get("tarefa_ativa"),
        "pr": receipt.get("pr_ativo"),
        "branch": receipt.get("branch_ativa"),
        "next_after_merge": receipt.get("proxima_apos_merge"),
    }


LIMITE_CANAL = ("resumo lido de um clone local do `entrada`, sem prova do HEAD remoto; só ids e códigos de veredito, nunca o texto das respostas; "
                "resposta PARADO ou RECUSADA não é resultado (E49, E55)")
MAX_IDS_CANAL = 100


def _n1x_resumo(base):
    """Rodadas N1X persistidas no `entrada` (E78): veredito e códigos por comando, nunca o texto do Notebook. Falha vira `disponivel: False`, sem derrubar o canal ENG."""
    try:
        e = _n1x.estado(base)
        return {"disponivel": True, "rodadas": dict(sorted(e["rodadas"].items())[:MAX_IDS_CANAL]), "sem_meta_persistida": e["sem_meta_persistida"][:MAX_IDS_CANAL]}
    except Exception as exc:  # noqa: BLE001
        return {"disponivel": False, "motivo": "falha ao ler as rodadas N1X (%s)" % type(exc).__name__}


def canal_resumo(entrada):
    """Resumo SOMENTE LEITURA do canal de engenharia (E49) para o START: ids e códigos, nunca o conteúdo das respostas. Qualquer falha vira `disponivel: False`."""
    try:
        base = Path(entrada)
        if not base.is_dir() or base.is_symlink():
            return {"disponivel": False, "motivo": "clone do entrada ausente", "limite": LIMITE_CANAL}
        e = _canal.estado(base)
        return {"disponivel": True, "parada_ativa": bool(e["parada_ativa"]),
                "aguardando_resposta": sorted(e["aguardando_resposta"])[:MAX_IDS_CANAL],
                "a_conferir": sorted(e["a_conferir"])[:MAX_IDS_CANAL],
                "aceitas": sorted(e["aceitas"])[:MAX_IDS_CANAL],
                "aceitas_mas_paradas": dict(sorted(e["aceitas_mas_paradas"].items())[:MAX_IDS_CANAL]),
                "recusadas": dict(sorted(e["recusadas"].items())[:MAX_IDS_CANAL]),
                "n1x": _n1x_resumo(base),
                "limite": LIMITE_CANAL}
    except Exception as exc:  # noqa: BLE001 — o START não pode cair por causa do canal
        return {"disponivel": False, "motivo": "falha ao ler o canal (%s)" % type(exc).__name__, "limite": LIMITE_CANAL}


class ReadOnlyAgentBroker:
    """Só oferece START e leitura de contexto. Não expõe ferramentas de escrita."""
    def __init__(self, root, trusted_head, role, *, sha_origin=None, producao=False, entrada=None):
        if role not in ROLES:
            raise StartBlocked("Papel de agente não permitido")
        if sha_origin not in (None, "") and sha_origin not in ORIGENS:
            raise StartBlocked("Origem do SHA desconhecida")
        if producao and sha_origin not in ORIGENS_EXTERNAS:  # GC-2: START de produção não aceita SHA circular nem sem origem
            raise StartBlocked("START de produção exige SHA de origem externa declarada (orquestrador ou ci)")
        self._sha_origin = sha_origin or "nao_declarada"
        self._root = Path(root).resolve()
        self._trusted_head = trusted_head
        self._role = role
        self._entrada = entrada
        self._mode = ROLE_MODE[role]
        self._snapshot = verify_start(self._root, trusted_head, self._mode)

    def _refresh(self):
        fresh = verify_start(self._root, self._trusted_head, self._mode)
        if fresh["hashes"] != self._snapshot["hashes"]:
            raise StartBlocked("Arquivos mudaram após START; criar nova sessão")
        return fresh

    def request(self, action):
        if action not in READ_ACTIONS:
            raise StartBlocked("Operações externas não habilitadas neste broker")
        current = self._refresh()
        receipt = {
            "status": "start_verified",
            "scope": "local_read_only",
            "role": self._role,
            "action": action,
            "head": self._trusted_head,
            "sha_origin": self._sha_origin,
            "sha_limite": LIMITE_SHA[self._sha_origin],
            "mode": self._mode,
            "mandatory": list(current["files"]),
            "sha256": dict(current["hashes"]),
            "task": current["task"],
            "pr": current["pr"],
            "external_effects_enabled": False,
        }
        if self._entrada:  # E55: o resumo do canal só aparece se o chamador apontou o clone; sem ele o recibo é o de sempre
            receipt["canal"] = canal_resumo(self._entrada)
        return receipt

    def model_context(self):
        """Entregar o texto lido à futura chamada ao modelo; sem afirmar compreensão."""
        current = self._refresh()
        permitted = ("AGENTS.md", "ROADMAP.md", "PRODUCT.md", "memory/HANDOFF.md",
                     "state/CURRENT.json", "state/WORKFLOW.json")
        context = {}
        for name in current["files"]:
            if name not in permitted:
                raise StartBlocked("Documento não permitido no contexto do modelo")
            candidate = self._root / name
            if candidate.is_symlink() or not candidate.resolve().is_relative_to(self._root):
                raise StartBlocked("Caminho obrigatório redirecionado")
            raw = candidate.read_bytes()
            if len(raw) > 96 * 1024:  # 64 KiB até 02/12/2026; 96 KiB por decisão dele no mesmo dia (E124)
                raise StartBlocked("Documento extenso demais para START automático")
            if hashlib.sha256(raw).hexdigest() != current["hashes"][name]:
                raise StartBlocked("Documento mudou entre validação e entrega")
            context[name] = raw.decode("utf-8")
        return {"head": self._trusted_head, "role": self._role,
                "mode": self._mode, "documents": context,
                "sha256": dict(current["hashes"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--role", choices=sorted(ROLES), required=True)
    parser.add_argument("--check", action="store_true", required=True)
    parser.add_argument("--root", default=".")
    parser.add_argument("--entrada", default=os.environ.get("UFMS_ENTRADA_CLONE", ""), help="clone local do repositório entrada (opcional): inclui o resumo do canal no recibo")
    parser.add_argument("--producao", action="store_true", help="exige origem externa do SHA (UFMS_TRUSTED_HEAD_SHA_ORIGIN=orquestrador|ci)")
    args = parser.parse_args()
    try:
        broker = ReadOnlyAgentBroker(
            args.root, os.environ.get("UFMS_TRUSTED_HEAD_SHA", ""), args.role,
            sha_origin=os.environ.get("UFMS_TRUSTED_HEAD_SHA_ORIGIN", ""), producao=args.producao, entrada=args.entrada or None)
        print(json.dumps(broker.request("start"), ensure_ascii=False, sort_keys=True))
    except (StartBlocked, OSError, UnicodeError) as exc:
        print("BLOQUEADO: " + str(exc), file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
