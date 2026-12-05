#!/usr/bin/env bash
# Atos dele no Termux (E126): prepara a colagem do hook N1X só-app e confere o repositório de dados. NÃO cola, NÃO envia, NÃO grava no repositório; só gera arquivos em ~ e copia para a área de transferência.
# Uso (sempre com o diretório; regra dele de 05/12/2026):
#       cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_dele.sh hook      # gera m1.txt, m2.txt, m3.txt e copia uma de cada vez (Enter para a próxima)
#       bash scripts/termux_atos_dele.sh dados     # confere se o repositório de dados existe e é privado e mostra o passo de acesso
# Por padrão o repositório é o que contém este script (ou UFMS_REPO).
# Opções (para teste): --sem-pull, --sem-espera, --sem-clipboard, --saida DIR, --hook-id ID
set -euo pipefail
cmd="${1:-}"; shift || true
repo="${UFMS_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"; saida="$HOME"; hook_id="6894e510"; pull=1; espera=1; clip=1
while [ $# -gt 0 ]; do
  case "$1" in
    --sem-pull) pull=0;; --sem-espera) espera=0;; --sem-clipboard) clip=0;;
    --saida) saida="$2"; shift;; --hook-id) hook_id="$2"; shift;;
    *) echo "opção desconhecida: $1" >&2; exit 2;;
  esac; shift
done
if [ "$cmd" = "hook" ]; then
  cd "$repo"
  if [ "$pull" = 1 ]; then git pull --ff-only; fi
  python scripts/canal_n1x.py --mensagens-atualizar "$hook_id" > "$saida/msgs.txt"
  python - "$saida" <<'PY'
import pathlib, sys
d = pathlib.Path(sys.argv[1])
partes = (d / "msgs.txt").read_text(encoding="utf-8").split("\n=====\n")
assert len(partes) == 3, f"esperava 3 mensagens, vieram {len(partes)}"
partes[-1] = partes[-1].removesuffix("\n")  # o print do canal_n1x acrescenta uma quebra final
for i, p in enumerate(partes, 1):
    (d / f"m{i}.txt").write_text(p, encoding="utf-8")
print("tamanhos:", [len(p) for p in partes])
PY
  for i in 1 2 3; do
    if [ "$clip" = 1 ] && command -v termux-clipboard-set >/dev/null 2>&1; then
      termux-clipboard-set < "$saida/m$i.txt"; echo "Mensagem $i copiada. Cole na Zapia."
    else
      echo "Mensagem $i em $saida/m$i.txt (abra com: cat $saida/m$i.txt, selecione tudo e copie)."
    fi
    case "$i" in
      1) echo "Espere a Zapia responder 'PARTE 1/3 recebida'.";;
      2) echo "Espere 'PARTE 2/3 recebida'.";;
      3) echo "A Zapia monta e atualiza o hook. NÃO traga a resposta dela: me diga só 'colado'.";;
    esac
    if [ "$espera" = 1 ] && [ "$i" != 3 ]; then read -r -p "Enter para copiar a próxima... " _; fi
  done
elif [ "$cmd" = "dados" ]; then
  echo "1) Conferindo o repositório de dados (precisa de gh autenticado):"
  gh api repos/Andraus35/ufms-meu-estudo-dados --jq '{private,visibility}' || echo "Não achei (404 ou sem login do gh): me diga."
  echo "2) Dar acesso ao app Claude GitHub (navegador, não o Termux): https://github.com/apps/claude/installations/select_target"
  echo "   Em Repository access, acrescente ufms-meu-estudo-dados e salve. Depois me diga 'acesso liberado'. NÃO cole token no chat."
else
  echo "uso: bash scripts/termux_atos_dele.sh {hook|dados} [--sem-pull] [--sem-espera] [--sem-clipboard] [--saida DIR] [--hook-id ID]" >&2; exit 2
fi
