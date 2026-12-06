#!/data/data/com.termux/files/usr/bin/bash
# piloto.sh (item RT, S11): o PROPRIETÁRIO entrega, DENTRO DA JANELA DO PILOTO aprovada (PJ), UM caderno real: primeiro a RECOMENDAÇÃO e depois o RESULTADO, pela fila da `entrada`,
# e confere por leitura que o fluxo promoveu cada evento a `dados`, SEM mostrar nenhum número. A entrada vem de `piloto_entrada.py` (esquema e filtro do portão), a partir de um
# arquivo SEU, FORA do repositório (--dados). Sem marca de sintético: o evento é real e fica no histórico (só de acréscimo).
# Pré-condições (conferidas aqui, por leitura; BLOQUEIAM se faltarem): fluxo instalado no SHA que fixa; no SHA fixado `private_flow_promotion_enabled` = true e
# `personal_results_writes_enabled` = false (a do público NUNCA liga); consentimento v4 em `dados`; fila vazia; `entrada` e `dados` privados; janela de até 24 h.
# Uso:  bash scripts/termux/piloto.sh ~/piloto/dados.json        (dentro do clone atualizado, `gh` logado, curl, python)
# Códigos de saída: 0 tudo conferido; 1 bloqueado; 2 divergências listadas no fim. O token entra por entrada OCULTA e vai por stdin ao curl.
set -eu
umask 077
export PYTHONDONTWRITEBYTECODE=1
PUBLIC="Andraus35/UFMS-MEU-ESTUDO"
ENTRADA="Andraus35/ufms-meu-estudo-entrada"
DADOS="Andraus35/ufms-meu-estudo-dados"
WF=".github/workflows/promover.yml"
API="https://api.github.com"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
DIV=0
falha() { echo "BLOQUEADO: $1" >&2; exit 1; }
div() { echo "  DIVERGE   $1"; DIV=$((DIV+1)); }
ok() { echo "  OK        $1"; }
ARQ_DADOS="${1:-}"
[ -n "$ARQ_DADOS" ] && [ -f "$ARQ_DADOS" ] || falha "informe o arquivo com os seus números (fora do repositório): bash scripts/termux/piloto.sh ~/piloto/dados.json"
for cmd in gh curl python base64; do command -v "$cmd" >/dev/null 2>&1 || falha "falta o comando $cmd."; done
[ -f "$ROOT/scripts/piloto_entrada.py" ] || falha "rode dentro do clone atualizado (falta scripts/piloto_entrada.py)."
gh auth status >/dev/null 2>&1 || falha "faça 'gh auth login' antes."
TMP="$(mktemp -d)"; chmod 700 "$TMP"; trap 'rm -rf "$TMP"; unset TOKEN' EXIT
pergunta() { local r; printf '%s Digite %s para continuar (Enter pula): ' "$2" "$1"; read -r r || r=""; [ "$r" = "$1" ]; }
b64d() { base64 -d 2>/dev/null; }

echo "== 1. Pré-condições (leitura com a sua credencial) =="
[ "$(gh api "repos/$ENTRADA" --jq '.private' 2>/dev/null)" = "true" ] || falha "$ENTRADA não é privado ou não existe."
[ "$(gh api "repos/$DADOS" --jq '.private' 2>/dev/null)" = "true" ] || falha "$DADOS não é privado ou não existe."
gh variable get FLUXO_SHA256 --repo "$ENTRADA" >/dev/null 2>&1 || falha "falta a variável FLUXO_SHA256 em $ENTRADA."
gh api "repos/$ENTRADA/actions/secrets" --jq '.secrets[].name' 2>/dev/null | grep -qx 'DADOS_TOKEN' || falha "falta o segredo DADOS_TOKEN em $ENTRADA."
gh api "repos/$DADOS/contents/consent-v4.json" --jq '.sha' >/dev/null 2>&1 || falha "falta o consent-v4.json em $DADOS."
FLUXO="$(gh api "repos/$ENTRADA/contents/$WF" --jq '.content' 2>/dev/null | b64d || true)"
[ -n "$FLUXO" ] || falha "o fluxo $WF não está instalado em $ENTRADA."
SHA_FIXADO="$(printf '%s\n' "$FLUXO" | sed -n 's/^  VALIDADOR_SHA: *//p' | head -1 | tr -d '[:space:]')"
[ "${#SHA_FIXADO}" -eq 40 ] || falha "o fluxo não tem um SHA de validador de 40 caracteres."
SETTINGS="$(gh api "repos/$PUBLIC/contents/settings.json?ref=$SHA_FIXADO" --jq '.content' 2>/dev/null | b64d || true)"
[ -n "$SETTINGS" ] || falha "não consegui ler o settings.json do SHA fixado (${SHA_FIXADO:0:12})."
printf '%s' "$SETTINGS" | python -c 'import json,sys; s=json.load(sys.stdin)["storage"]; sys.exit(0 if s.get("private_flow_promotion_enabled") is True else 1)' 2>/dev/null \
  || falha "a flag private_flow_promotion_enabled NÃO está ligada no SHA fixado (${SHA_FIXADO:0:12}): a janela não está aberta ou o fluxo não foi reinstalado."
printf '%s' "$SETTINGS" | python -c 'import json,sys; s=json.load(sys.stdin)["storage"]; sys.exit(0 if s.get("personal_results_writes_enabled") is False else 1)' 2>/dev/null \
  || falha "a flag personal_results_writes_enabled do público deveria seguir falsa neste SHA."
FILA_PREVIA="$(gh api "repos/$ENTRADA/contents/fila/entradas" --jq 'length' 2>/dev/null || echo 0)"
case "$FILA_PREVIA" in ''|*[!0-9]*) FILA_PREVIA=0;; esac
[ "$FILA_PREVIA" -eq 0 ] || falha "há $FILA_PREVIA arquivo(s) parado(s) em fila/entradas: apague-os pela página do GitHub antes."
contar() { gh api "repos/$DADOS/git/trees/HEAD?recursive=1" --jq '[.tree[] | select(.type=="blob") | select(.path|startswith("eventos/"))] | length' 2>/dev/null || echo 0; }
echo "[ok] fluxo no SHA ${SHA_FIXADO:0:12}; flag do fluxo ligada nele; v4 presente; fila vazia."

echo "== 2. As entradas (esquema e filtro do portão; nada é mostrado além do nome e do caminho) =="
python "$ROOT/scripts/piloto_entrada.py" recomendacao --dados "$ARQ_DADOS" --saida "$TMP/rec.json" > "$TMP/rec.txt" || falha "recusada a recomendação (veja a mensagem acima)."
python "$ROOT/scripts/piloto_entrada.py" resultado --dados "$ARQ_DADOS" --saida "$TMP/res.json" > "$TMP/res.txt" || falha "recusado o resultado (veja a mensagem acima)."
REC_NOME="$(sed -n 's/^NOME=//p' "$TMP/rec.txt")"; REC_EV="$(sed -n 's/^EVENTO=//p' "$TMP/rec.txt")"
RES_NOME="$(sed -n 's/^NOME=//p' "$TMP/res.txt")"; RES_EV="$(sed -n 's/^EVENTO=//p' "$TMP/res.txt")"
[ -n "$REC_NOME" ] && [ -n "$REC_EV" ] && [ -n "$RES_NOME" ] && [ -n "$RES_EV" ] || falha "a montagem não devolveu nomes e caminhos."
ok "recomendação $REC_NOME e resultado $RES_NOME montados."

pergunta PILOTO "Gravar 2 entradas REAIS em fila/entradas de $ENTRADA e deixar o fluxo promovê-las a $DADOS (histórico só de acréscimo; um caderno)?" || { echo "Nada foi feito."; exit 1; }
printf 'Cole o token "zapia token" (só `entrada`; NÃO o zapia_dados) e tecle Enter (não aparece): '
read -rs TOKEN || TOKEN=""; echo
[ -n "$TOKEN" ] || falha "token vazio."
case "$TOKEN" in github_pat_*) ;; *) falha "não parece fine-grained (github_pat_...).";; esac
printf '%s' "$TOKEN" | LC_ALL=C grep -qE '^[!-~]{8,1024}$' || falha "o token tem caractere fora do padrão."

entregar() {  # $1 nome, $2 arquivo, $3 caminho do evento previsto
  local nome="$1" arq="$2" ev="$3" antes corpo code sha run linha status conc
  antes="$(contar)"
  corpo="$(python - "$arq" "$nome" <<'PY'
import base64, json, sys
print(json.dumps({"message": "piloto: entrada " + sys.argv[2], "branch": "main", "content": base64.b64encode(open(sys.argv[1], "rb").read()).decode()}))
PY
)"
  code="$(printf 'header = "Authorization: Bearer %s"\n' "$TOKEN" | curl -sS -K - -X PUT -o "$TMP/resp.json" -w '%{http_code}' \
    -H 'Accept: application/vnd.github+json' -H 'X-GitHub-Api-Version: 2022-11-28' -H 'Content-Type: application/json' \
    --data "$corpo" "$API/repos/$ENTRADA/contents/fila/entradas/$nome" 2>/dev/null || printf '000')"
  [ "$code" = "201" ] || falha "a gravação de $nome falhou (código $code); nada mais foi feito."
  sha="$(python -c 'import json,sys;print(json.load(open(sys.argv[1]))["commit"]["sha"])' "$TMP/resp.json" 2>/dev/null || true)"
  [ -n "$sha" ] || falha "gravou $nome, mas não li o SHA do commit."
  ok "entrada $nome gravada (commit ${sha:0:12})."
  run=""; status=""; conc=""
  for _ in $(seq 1 "${PILOTO_TENTATIVAS:-30}"); do
    linha="$(gh run list --repo "$ENTRADA" --workflow promover.yml --limit 10 --json databaseId,headSha,status,conclusion 2>/dev/null | \
      python -c 'import json,sys; sha=sys.argv[1]; r=[x for x in json.load(sys.stdin) if x["headSha"]==sha]; print((str(r[0]["databaseId"])+" "+str(r[0]["status"])+" "+str(r[0]["conclusion"])) if r else "")' "$sha" 2>/dev/null || true)"
    if [ -n "$linha" ]; then set -- $linha; run="${1:-}"; status="${2:-}"; conc="${3:-}"; [ "$status" = "completed" ] && break; fi
    sleep "${PILOTO_INTERVALO:-10}"
  done
  [ -n "$run" ] || { div "nenhuma execução do fluxo apareceu para $nome"; return 0; }
  if [ "$status" = "completed" ] && [ "$conc" = "success" ]; then ok "fluxo concluído (execução $run)."; else div "fluxo de $nome sem sucesso (status $status, conclusão $conc)"; fi
  if gh run view "$run" --repo "$ENTRADA" --log 2>/dev/null | grep -q 'FLAG_DESLIGADA'; then div "o runner respondeu FLAG_DESLIGADA para $nome"; fi
  [ "$(contar)" -eq $((antes + 1)) ] 2>/dev/null && ok "dados ganhou exatamente 1 evento." || div "contagem de eventos em dados inesperada após $nome"
  # leitura de volta SEM imprimir valores: só tipo, escritor, quem entregou e se a marca de teste está ausente
  gh api "repos/$DADOS/contents/$ev" --jq '.content' 2>/dev/null | b64d | python -c '
import json, sys
d = json.load(sys.stdin); e = d["envelope"]
assert "sintetico" not in e, "evento marcado como teste"
assert e.get("escritor") == "fluxo" and e.get("entregue_por") == "zapia", "autoria inesperada"
assert d["evento"]["type"] in ("caderno_recomendado", "attempt_recorded"), "tipo inesperado"
print("   hash_corpo", e.get("hash_corpo", "")[:12], "validador", e.get("validador_sha", "")[:12])
' 2>/dev/null && ok "evento lido de volta em $ev (envelope conferido; valores não exibidos)." || div "o evento $ev não existe em dados ou o envelope não confere"
  gh api "repos/$ENTRADA/contents/fila/entradas/$nome" --jq '.sha' >/dev/null 2>&1 && div "a entrada $nome ainda está na fila" || ok "a entrada saiu da fila."
  gh api "repos/$ENTRADA/contents/recibos/$nome" --jq '.sha' >/dev/null 2>&1 && ok "recibo em recibos/$nome." || div "não achei o recibo de $nome"
}

echo "== 3. Recomendação =="
entregar "$REC_NOME" "$TMP/rec.json" "$REC_EV"
[ "$DIV" -eq 0 ] || { unset TOKEN; echo "RESULTADO: $DIV divergência(s) na recomendação; o resultado NÃO foi entregue. Feche a janela." >&2; exit 2; }
echo "== 4. Resultado =="
entregar "$RES_NOME" "$TMP/res.json" "$RES_EV"
unset TOKEN
echo "== 5. Ponte efetiva: a Zapia no caminho de cada elo (scripts/piloto_ponte.py) =="
# Sem esta conferencia o piloto NUNCA conclui "ciclo conferido". O manifesto (gemini, tec, ida) e SEU e fica fora do repositorio; a evidencia da VOLTA e montada aqui:
# 2 eventos promovidos e lidos de volta (acima). A autoria vale `dono_com_token_da_zapia` (este roteiro usa o zapia token no lugar dela) e isso reprova o elo VOLTA:
# so `PILOTO_AUTORIA=zapia_chat` (a Zapia entregou o resultado do estudante pela conversa dela) o aprova, e e uma declaracao sua que o relatorio registra como RELATADA.
CLONE="${PILOTO_ENTRADA_CLONE:-$HOME/ufms-meu-estudo-entrada}"; MANIF="${PILOTO_PONTE_MANIFESTO:-$HOME/piloto/ponte.json}"
if [ ! -d "$CLONE/comandos" ] || [ ! -f "$MANIF" ]; then
  div "ponte NAO conferida: falta o clone da entrada ($CLONE) ou o manifesto da ponte ($MANIF)"
else
  python - "$MANIF" "$TMP/ponte.json" "${PILOTO_AUTORIA:-dono_com_token_da_zapia}" <<'PY' || div "manifesto da ponte ilegivel"
import json, sys
m = json.load(open(sys.argv[1], encoding="utf-8"))
m["volta"] = {"eventos_promovidos": 2, "readback": True, "autoria": sys.argv[3]}
json.dump(m, open(sys.argv[2], "w", encoding="utf-8"))
PY
  if [ -f "$TMP/ponte.json" ]; then
    python "$ROOT/scripts/piloto_ponte.py" --entrada "$CLONE" --manifesto "$TMP/ponte.json" || div "a ponte efetiva NAO foi provada (veja os elos acima)"
  fi
fi
echo "== Resumo =="
echo "Os dois eventos permanecem em $DADOS (histórico só de acréscimo). FECHE A JANELA agora: PR de fechamento, depois ATUALIZAR o fluxo (roteiro PJ, passos 9 e 10)."
if [ "$DIV" -eq 0 ]; then echo "RESULTADO: ciclo do piloto conferido por leitura de volta e ponte efetiva (relato seu não é prova independente)."; exit 0; fi
echo "RESULTADO: $DIV divergência(s); feche a janela e não use o fluxo para novos resultados." >&2; exit 2
