#!/usr/bin/env bash
# Limpeza das branches remotas ja mescladas (E107, 05/12/2026). Roda no Termux ou no PC DELE (token dele); o proxy da sessao do agente recusa escrita em refs.
# Uso: cd /home/user/UFMS-MEU-ESTUDO && bash scripts/termux_limpar_branches.sh            (so mostra o que faria)
#      cd /home/user/UFMS-MEU-ESTUDO && bash scripts/termux_limpar_branches.sh --apagar   (cria a tag de arquivo e depois apaga a branch)
# Seguranca: para cada branch, primeiro cria a tag arquivo/branches/<nome> no mesmo commit; se a tag falhar, NAO apaga a branch.
set -u
REPO="Andraus35/UFMS-MEU-ESTUDO"
LISTA="$(dirname "$0")/../docs/governanca/E107_LISTA_BRANCHES_A_APAGAR.txt"
MODO="${1:-}"
[ -f "$LISTA" ] || { echo "lista nao encontrada: $LISTA"; exit 2; }
command -v gh >/dev/null || { echo "gh nao instalado"; exit 2; }
ok=0; falha=0
while IFS= read -r nome; do
  case "$nome" in ''|'#'*) continue;; esac
  case "$nome" in main|ccr-d4d7c432-uuwyac) echo "PULA protegida: $nome"; continue;; esac
  sha=$(gh api "repos/$REPO/git/ref/heads/$nome" --jq .object.sha 2>/dev/null) || { echo "JA NAO EXISTE: $nome"; continue; }
  if [ "$MODO" != "--apagar" ]; then echo "faria: tag arquivo/branches/$nome em ${sha:0:8} e apagar $nome"; continue; fi
  if gh api -X POST "repos/$REPO/git/refs" -f "ref=refs/tags/arquivo/branches/$nome" -f "sha=$sha" >/dev/null 2>&1 || gh api "repos/$REPO/git/ref/tags/arquivo/branches/$nome" >/dev/null 2>&1; then
    if gh api -X DELETE "repos/$REPO/git/refs/heads/$nome" >/dev/null 2>&1; then echo "OK: $nome"; ok=$((ok+1)); else echo "FALHOU apagar: $nome"; falha=$((falha+1)); fi
  else echo "FALHOU tag (branch mantida): $nome"; falha=$((falha+1)); fi
done < "$LISTA"
echo "apagadas=$ok falhas=$falha (modo: ${MODO:-simulacao})"
