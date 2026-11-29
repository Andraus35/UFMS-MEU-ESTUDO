#!/data/data/com.termux/files/usr/bin/bash
# pedido_hook.sh (PP-13): renderiza o texto do hook de Gmail do Notebook a partir do `meta.json` do kit N1, OFFLINE, e confere o tamanho.
# ATO DO PROPRIETÁRIO, no Termux. Só lê $N1_DIR/meta.json e escreve $N1_DIR/hook.txt. Não grava nada no GitHub, não cria nonce nem hash novo
# (NUNCA rode `prova_n1.sh preparar` depois de `colocar`: muda nonce e hash). Reconstruído do que o chat descreveu: o original de 29/11/2026
# nunca foi gravado no repositório. Depois: bash scripts/termux/partes_hook.sh 1, 2 e 3.
# Códigos: 0 ok; 1 bloqueado.
set -eu
umask 077
export PYTHONDONTWRITEBYTECODE=1
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
N1_DIR="${N1_DIR:-$HOME/n1}"
META="$N1_DIR/meta.json"
HOOK="$N1_DIR/hook.txt"
command -v python >/dev/null 2>&1 || { echo "BLOQUEADO: falta o comando python." >&2; exit 1; }
[ -f "$META" ] || { echo "BLOQUEADO: falta $META (o kit é gerado por: N1_PREFIXO=... bash scripts/termux/prova_n1.sh preparar)." >&2; exit 1; }
python "$ROOT/scripts/renderiza_hook_n1.py" --meta "$META" --saida "$HOOK" || { echo "BLOQUEADO: o renderizador recusou (meta sem itens, hash inválido ou texto acima de 4000)." >&2; exit 1; }
python - "$HOOK" <<'PY'
import sys
t = open(sys.argv[1], encoding="utf-8").read()
if not t or len(t) > 4000:
    sys.exit(f"BLOQUEADO: o hook tem {len(t)} caracteres; o limite da ferramenta da Zapia é 4000.")
print(f"Hook gravado: {len(t)} caracteres (limite 4000).")
PY
echo "Próximo: bash $HERE/partes_hook.sh 1   (depois 2 e 3; cole na Zapia o CONTEÚDO da mensagem, nunca o comando de shell)."
