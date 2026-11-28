#!/usr/bin/env bash
# Confere o token da Zapia no entrada (perfil privado_issues, emenda E54). SOMENTE LEITURA: nao cria issue, nao grava arquivo,
# nao imprime nem salva o token (as sondas de escrita mandam corpo vazio e falham na validacao).
set -u
DIR="$HOME/UFMS-MEU-ESTUDO"
echo "== 1. Dependencias =="
for p in git curl python; do command -v "$p" >/dev/null 2>&1 || { echo "instalando $p"; pkg install -y "$p" >/dev/null 2>&1 || { echo "FALHOU: pkg install $p"; exit 1; }; }; done
echo "ok"
echo "== 2. Repositorio atualizado =="
if [ -d "$DIR/.git" ]; then
  git -C "$DIR" fetch -q origin main && git -C "$DIR" checkout -q main && git -C "$DIR" pull -q --ff-only origin main || { echo "FALHOU ao atualizar $DIR"; exit 1; }
else
  git clone -q https://github.com/Andraus35/UFMS-MEU-ESTUDO "$DIR" || { echo "FALHOU ao clonar"; exit 1; }
fi
git -C "$DIR" log -1 --format='commit %h: %s'
grep -q 'privado_issues' "$DIR/scripts/termux/verifica_token.sh" || { echo "FALHOU: esta copia nao tem o perfil privado_issues"; exit 1; }
echo "== 3. Sonda do token (cole o token da Zapia no campo oculto) =="
# ISSUE=12: issue que EXISTE no entrada (a padrao antiga, 75, so existe no repositorio publico e dava 404 enganoso)
cd "$DIR" && ISSUE=12 PERFIL=privado_issues bash scripts/termux/verifica_token.sh
RC=$?
echo
echo "Codigo de saida: $RC (0 = CONFERE; 1 = DIVERGE)."
echo "Mostre ao Claude SOMENTE as linhas de resultado, nunca o token."
exit $RC
