#!/usr/bin/env bash
# Atos dele no B1-PONTE e na limpeza de branches (E130, E107), no Termux. Cada comando traz o diretório (regra dele de 05/12/2026).
# Nada aqui cola na Zapia nem envia texto de estudo; só lê, e a limpeza usa o TOKEN DELE (o proxy da sessão do agente recusa escrita em refs).
#
# Uso (copie a linha inteira):
#   cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_b1.sh preparar           # atualiza o clone e confere as ferramentas
#   cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_b1.sh branches           # SIMULAÇÃO da limpeza das 61 branches (não apaga nada)
#   cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_b1.sh branches-apagar    # cria a tag arquivo/branches/<nome> e só então apaga a branch
#   cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_b1.sh pp01               # rótulo formal da n1e: imprime só veredito e códigos
#   cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_b1.sh status             # estado do clone e das branches (leitura)
#   cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_b1.sh hook-recorrente    # DESATIVADO ate o gatilho ser decidido e o formato de 3 partes existir
# Variáveis opcionais: UFMS_REPO (clone deste repositório), UFMS_ENTRADA (clone do entrada), UFMS_N1 (pasta com meta.json e fonte-n1.txt).
set -u
cmd="${1:-}"
repo="${UFMS_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
entrada="${UFMS_ENTRADA:-$HOME/ufms-meu-estudo-entrada}"
n1="${UFMS_N1:-$HOME/n1}"
cd "$repo" || { echo "pasta do repositório não encontrada: $repo"; exit 2; }

precisa() { command -v "$1" >/dev/null 2>&1 || { echo "falta a ferramenta: $1 (pkg install $2)"; exit 2; }; }

case "$cmd" in
  preparar)
    precisa git git; precisa gh gh; precisa python python
    git pull --ff-only
    gh auth status >/dev/null 2>&1 && echo "gh autenticado" || { echo "rode antes: gh auth login"; exit 2; }
    [ -d "$entrada/.git" ] && (cd "$entrada" && git pull --ff-only) || echo "aviso: clone do entrada não encontrado em $entrada (defina UFMS_ENTRADA)"
    echo "pronto"
    ;;
  branches)
    precisa gh gh
    bash scripts/termux_limpar_branches.sh
    ;;
  branches-apagar)
    precisa gh gh
    echo "Vai criar a tag de arquivo e apagar as branches da lista (docs/governanca/E107_LISTA_BRANCHES_A_APAGAR.txt)."
    read -r -p "Confirma? digite apagar: " r
    [ "$r" = "apagar" ] || { echo "cancelado"; exit 1; }
    bash scripts/termux_limpar_branches.sh --apagar
    echo "Agora diga 'apagadas' ao agente para ele conferir por leitura."
    ;;
  pp01)
    precisa python python
    [ -f "$n1/meta.json" ] && [ -f "$n1/fonte-n1.txt" ] || { echo "faltam $n1/meta.json e $n1/fonte-n1.txt"; exit 2; }
    [ -d "$entrada/.git" ] || { echo "clone do entrada não encontrado em $entrada"; exit 2; }
    (cd "$entrada" && git pull --ff-only)
    python scripts/volta_n1.py --entrada "$entrada" --meta "$n1/meta.json" --fonte "$n1/fonte-n1.txt" --gates
    echo "Copie ao agente só o veredito e os códigos acima (nunca texto do Notebook)."
    ;;
  hook-recorrente)
    # DESATIVADO (05/12/2026): o texto cru nao e o formato de colagem permitido (partes <<<INICIO PARTE k/3>>>) e o gatilho do hook recorrente ainda nao foi decidido.
    echo "hook-recorrente: ainda NAO disponivel. Falta (1) o gatilho do hook recorrente (decisao dele) e (2) o gerador no formato de 3 partes. Nao cole nada na Zapia por este comando."
    exit 3
    ;;
  status)
    git status -sb | head -3
    git log --oneline -1
    gh api "repos/Andraus35/UFMS-MEU-ESTUDO/branches?per_page=100" --jq 'length' 2>/dev/null | sed 's/^/branches (1ª página): /'
    gh api "repos/Andraus35/UFMS-MEU-ESTUDO/git/matching-refs/tags/arquivo/branches" --jq 'length' 2>/dev/null | sed 's/^/tags arquivo\/branches: /'
    ;;
  *)
    echo "uso: bash scripts/termux_atos_b1.sh {preparar|branches|branches-apagar|pp01|status|hook-recorrente}" >&2
    exit 2
    ;;
esac
