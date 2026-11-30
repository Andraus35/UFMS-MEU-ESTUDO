#!/usr/bin/env python3
"""protecoes_repo: leitura e avaliação das proteções do repositório no GitHub (PP-16, E76; gate G4.3 do bloco 4).

  --ler [--repo dono/nome]   LÊ (só leitura, `gh api` REST) a proteção da `main`, as configurações de segurança, os rulesets e os erros do CODEOWNERS, e imprime o
                             instantâneo em JSON com data e hora. Precisa de `gh` autenticado; não grava nada e nunca pede o token.
  --check [--arquivo F]      avalia um instantâneo JÁ gravado (padrão: docs/governanca/E76_LEITURA_20261130.json) contra a política mínima; offline.

Política mínima (reprova se faltar): `main` protegida; check obrigatório `validate` com ramo atualizado (strict); sem force push e sem exclusão; regras valem para administradores;
conversas resolvidas; secret scanning e push protection ligados; CODEOWNERS sem erro e cobrindo os arquivos de contrato.
LACUNAS (listadas, não reprovam; decisão dele): revisão de Code Owners não exigida; nenhuma aprovação obrigatória; Dependabot de segurança desligado.
Limites: o instantâneo vale na data lida; configurações que o token não alcança (permissões de Actions, aprovações de PR de fork) NÃO são verificadas aqui.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PADRAO = "docs/governanca/E76_LEITURA_20261130.json"
CONTRATO = ("/AGENTS.md", "/PRODUCT.md", "/agents/", "/.claude/", "/.github/")


def gh(args):
    r = subprocess.run(["gh", "api", *args], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise RuntimeError(f"gh api {' '.join(args)[:80]}: {(r.stderr or r.stdout).strip()[:200]}")
    return json.loads(r.stdout)


def repo_padrao():
    r = subprocess.run(["git", "-C", str(ROOT), "remote", "get-url", "origin"], capture_output=True, text=True)
    m = re.search(r"github\.com[:/]([^/\s]+/[^/\s]+?)(?:\.git)?\s*$", r.stdout.strip() + " ")
    return m.group(1) if m else None


def ler(repo, ler_api=gh):
    """Instantâneo só com os campos que a política usa (nada pessoal)."""
    p = ler_api([f"repos/{repo}/branches/main/protection"])
    r = ler_api([f"repos/{repo}"])
    rev = p.get("required_pull_request_reviews") or {}
    seg = r.get("security_and_analysis") or {}
    st = lambda k: (seg.get(k) or {}).get("status")  # noqa: E731
    return {
        "lido_em": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "repo": repo, "visibilidade": r.get("visibility"),
        "main": {"checks_obrigatorios": (p.get("required_status_checks") or {}).get("contexts") or [], "branch_atualizado_exigido": (p.get("required_status_checks") or {}).get("strict"),
                 "force_push": (p.get("allow_force_pushes") or {}).get("enabled"), "exclusao": (p.get("allow_deletions") or {}).get("enabled"),
                 "vale_para_administradores": (p.get("enforce_admins") or {}).get("enabled"), "conversas_resolvidas": (p.get("required_conversation_resolution") or {}).get("enabled"),
                 "pr_obrigatorio": bool(rev), "aprovacoes_exigidas": rev.get("required_approving_review_count"), "revisao_code_owners_exigida": rev.get("require_code_owner_reviews")},
        "seguranca": {"secret_scanning": st("secret_scanning"), "push_protection": st("secret_scanning_push_protection"), "dependabot_security_updates": st("dependabot_security_updates")},
        "rulesets": len(ler_api([f"repos/{repo}/rulesets"])), "rulesets_detalhe": rulesets_detalhe(repo, ler_api), "codeowners_erros": len(ler_api([f"repos/{repo}/codeowners/errors"]).get("errors") or []),
    }


def rulesets_detalhe(repo, ler_api=gh):
    """Rulesets que valem para a branch padrão: nome, enforcement, se exigem revisão de Code Owners e quem tem bypass (só campos da política)."""
    out = []
    for r in ler_api([f"repos/{repo}/rulesets"]):
        d = ler_api([f"repos/{repo}/rulesets/{r['id']}"])
        regra = next((x for x in d.get("rules") or [] if x.get("type") == "pull_request"), None)
        out.append({"nome": d.get("name"), "enforcement": d.get("enforcement"), "alvo": d.get("target"),
                    "branch_padrao": "~DEFAULT_BRANCH" in (((d.get("conditions") or {}).get("ref_name") or {}).get("include") or []),
                    "code_owners_review": bool(regra and (regra.get("parameters") or {}).get("require_code_owner_review")),
                    "aprovacoes_exigidas": (regra or {}).get("parameters", {}).get("required_approving_review_count") if regra else None,
                    "bypass": [f"{b.get('actor_type')}:{b.get('actor_id')}:{b.get('bypass_mode')}" for b in d.get("bypass_actors") or []]})
    return out


def code_owners_exigido(s):
    """True se a revisão de Code Owners é exigida pela proteção clássica da main OU por um ruleset ATIVO sobre a branch padrão."""
    if (s.get("main") or {}).get("revisao_code_owners_exigida"):
        return True
    return any(r.get("code_owners_review") and r.get("enforcement") == "active" and r.get("branch_padrao") and r.get("alvo") == "branch"
               for r in s.get("rulesets_detalhe") or [])


def codeowners_cobre(texto):
    donos = {l.split()[0] for l in texto.splitlines() if l.strip() and not l.lstrip().startswith("#") and len(l.split()) >= 2}
    return [c for c in CONTRATO if c not in donos]


def avaliar(s, codeowners_texto):
    """(falhas, lacunas). Falha = política mínima violada; lacuna = decisão dele ainda não tomada."""
    f, m, seg = [], s.get("main") or {}, s.get("seguranca") or {}
    if not m:
        return ["instantâneo sem a proteção da main (a main não está protegida ou não foi lida)"], []
    if "validate" not in (m.get("checks_obrigatorios") or []):
        f.append("o check obrigatório `validate` não está exigido na main")
    if m.get("branch_atualizado_exigido") is not True:
        f.append("a main não exige o ramo atualizado antes do merge (strict)")
    for k, msg in (("force_push", "a main aceita force push"), ("exclusao", "a main aceita exclusão")):
        if m.get(k) is not False:
            f.append(msg + " (ou o valor não foi lido)")
    if m.get("vale_para_administradores") is not True:
        f.append("as regras da main não valem para administradores")
    if m.get("conversas_resolvidas") is not True:
        f.append("a main não exige conversas resolvidas")
    if seg.get("secret_scanning") != "enabled":
        f.append("secret scanning não está ligado")
    if seg.get("push_protection") != "enabled":
        f.append("push protection não está ligada")
    if s.get("codeowners_erros") != 0:
        f.append("o CODEOWNERS tem erro de sintaxe no GitHub (ou não foi lido)")
    f += [f"o CODEOWNERS não cobre {c}" for c in codeowners_cobre(codeowners_texto)]
    lac = []
    if not code_owners_exigido(s):
        lac.append("a revisão de Code Owners NÃO é exigida: o CODEOWNERS existe mas não vale como exigência (ato dele; INFERÊNCIA não testada: com um único mantenedor, o autor do PR não aprova o próprio PR e as regras valem para administradores, então ligar sem bypass pode travar o merge)")
    if not m.get("aprovacoes_exigidas") and not any((r.get("aprovacoes_exigidas") or 0) > 0 for r in s.get("rulesets_detalhe") or []):
        lac.append("nenhuma aprovação de PR é exigida (0): a proteção é o check e a conversa resolvida, não a revisão humana")
    if seg.get("dependabot_security_updates") != "enabled":
        lac.append("Dependabot de segurança desligado")
    return f, lac


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--ler", action="store_true")
    g.add_argument("--check", action="store_true")
    ap.add_argument("--repo")
    ap.add_argument("--arquivo", default=str(ROOT / PADRAO))
    a = ap.parse_args(argv)
    try:
        if a.ler:
            repo = a.repo or repo_padrao()
            if not repo:
                raise RuntimeError("informe --repo dono/nome")
            print(json.dumps(ler(repo), ensure_ascii=False, indent=2))
            return 0
        snap = json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
        falhas, lacunas = avaliar(snap, (ROOT / ".github/CODEOWNERS").read_text(encoding="utf-8"))
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as e:
        print("FALHA: " + str(e), file=sys.stderr)
        return 1
    for x in falhas:
        print("FALHA " + x)
    for x in lacunas:
        print("LACUNA " + x)
    print(f"PROTEÇÕES {'REPROVADAS' if falhas else 'OK'} (lido em {snap.get('lido_em')}; {len(lacunas)} lacuna(s) de decisão dele)")
    return 2 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
