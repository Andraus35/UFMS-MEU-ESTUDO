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
#   cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_b1.sh hook-via-criar     # colagem UNICA de criacao do hook HOOK (via para eu atualizar hooks pelo canal); 3 partes
#   cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_b1.sh rotular            # PP-06: rotula respostas pela rubrica (ok/falha); grava SO vereditos em ~/n1/rotulos.json
#   cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_b1.sh rotulos-resumo     # imprime so os vereditos agregados e a calibracao, para me trazer
#   cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_b1.sh hook-recorrente    # colagem unica de criacao do hook recorrente (gatilho ORDEM), em 3 partes; nao ativa rodada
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
    # Colagem UNICA de CRIACAO do hook recorrente (gatilho ORDEM, decisao dele de 05/12/2026), no formato permitido de 3 partes. NAO cria ordem nem ativa rodada.
    precisa python python
    git pull --ff-only
    saida="$HOME"
    python scripts/ponte_ordem.py --mensagens-criar --fonte-arquivo n1.txt --fonte-nome "Constituição Federal, art. 37, caput (texto oficial)" > "$saida/msgs-ordem.txt" || { echo "falhou ao gerar as mensagens"; exit 2; }
    python - "$saida" <<'PY'
import pathlib, sys
d = pathlib.Path(sys.argv[1])
partes = (d / "msgs-ordem.txt").read_text(encoding="utf-8").split("\n=====\n")
assert len(partes) == 3, f"esperava 3 mensagens, vieram {len(partes)}"
partes[-1] = partes[-1].removesuffix("\n")
for i, p in enumerate(partes, 1):
    (d / f"ordem-m{i}.txt").write_text(p, encoding="utf-8")
print("tamanhos:", [len(p) for p in partes])
PY
    for i in 1 2 3; do
      if command -v termux-clipboard-set >/dev/null 2>&1; then termux-clipboard-set < "$saida/ordem-m$i.txt"; echo "Mensagem $i copiada. Cole na Zapia."; else echo "Mensagem $i em $saida/ordem-m$i.txt (cat e copie)."; fi
      case "$i" in 1) echo "Espere 'PARTE 1/3 recebida'.";; 2) echo "Espere 'PARTE 2/3 recebida'.";; 3) echo "A Zapia cria o hook. NAO traga a resposta dela: diga so 'colado'.";; esac
      if [ "$i" != 3 ]; then read -r -p "Enter para copiar a proxima... " _; fi
    done
    ;;
  hook-via-criar)
    # Colagem UNICA de CRIACAO do hook HOOK (via do canal para atualizar hooks; decisao dele de 05/12/2026), em 3 partes. NAO atualiza nenhum outro hook.
    precisa python python
    git pull --ff-only
    saida="$HOME"
    python scripts/canal_hook.py --mensagens-criar > "$saida/msgs-hook.txt" || { echo "falhou ao gerar as mensagens"; exit 2; }
    python - "$saida" <<'PY'
import pathlib, sys
d = pathlib.Path(sys.argv[1])
partes = (d / "msgs-hook.txt").read_text(encoding="utf-8").split("\n=====\n")
assert len(partes) == 3, f"esperava 3 mensagens, vieram {len(partes)}"
partes[-1] = partes[-1].removesuffix("\n")
for i, p in enumerate(partes, 1):
    (d / f"hook-m{i}.txt").write_text(p, encoding="utf-8")
print("tamanhos:", [len(p) for p in partes])
PY
    for i in 1 2 3; do
      if command -v termux-clipboard-set >/dev/null 2>&1; then termux-clipboard-set < "$saida/hook-m$i.txt"; echo "Mensagem $i copiada. Cole na Zapia."; else echo "Mensagem $i em $saida/hook-m$i.txt (cat e copie)."; fi
      case "$i" in 1) echo "Espere 'PARTE 1/3 recebida'.";; 2) echo "Espere 'PARTE 2/3 recebida'.";; 3) echo "A Zapia cria o hook. NAO traga a resposta dela: diga so 'colado'.";; esac
      if [ "$i" != 3 ]; then read -r -p "Enter para copiar a proxima... " _; fi
    done
    ;;
  rotular)
    precisa python python
    [ -d "$entrada/.git" ] || { echo "clone do entrada nao encontrado em $entrada (defina UFMS_ENTRADA)"; exit 2; }
    git pull --ff-only; (cd "$entrada" && git pull --ff-only)
    python scripts/rotular_respostas.py --entrada "$entrada" --saida "$n1/rotulos.json" ${2:+--quantas "$2"}
    ;;
  rotulos-resumo)
    precisa python python
    python scripts/rotular_respostas.py --entrada "$entrada" --saida "$n1/rotulos.json" --resumo
    echo "Copie ao agente SO este resumo (vereditos agregados; nunca texto do Notebook)."
    ;;
  status)
    git status -sb | head -3
    git log --oneline -1
    gh api "repos/Andraus35/UFMS-MEU-ESTUDO/branches?per_page=100" --jq 'length' 2>/dev/null | sed 's/^/branches (1ª página): /'
    gh api "repos/Andraus35/UFMS-MEU-ESTUDO/git/matching-refs/tags/arquivo/branches" --jq 'length' 2>/dev/null | sed 's/^/tags arquivo\/branches: /'
    ;;
  *)
    echo "uso: bash scripts/termux_atos_b1.sh {preparar|branches|branches-apagar|pp01|status|hook-recorrente|hook-via-criar|rotular|rotulos-resumo}" >&2
    exit 2
    ;;
esac
