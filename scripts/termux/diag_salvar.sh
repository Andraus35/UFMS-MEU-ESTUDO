#!/data/data/com.termux/files/usr/bin/bash
# diag_salvar.sh (PP-13): gera o pedido de DIAGNÓSTICO MANUAL do passo "Salvar a fonte" no Gemini Notebook, sem hook. ATO DO PROPRIETÁRIO, no Termux.
# Só lê $N1_DIR/fonte-n1.txt (fonte pública do kit) e escreve $N1_DIR/diagnostico-salvar.txt. Não grava nada no GitHub. Versionado a partir da cópia de 29/11/2026.
# O resultado do diagnóstico é autorrelato da Zapia (confiança B, uma execução). Cole na Zapia o CONTEÚDO do arquivo, nunca o comando de shell.
# Códigos: 0 ok; 1 bloqueado.
set -eu
umask 077
export PYTHONDONTWRITEBYTECODE=1
N1_DIR="${N1_DIR:-$HOME/n1}"
FONTE="$N1_DIR/fonte-n1.txt"
OUT="$N1_DIR/diagnostico-salvar.txt"
[ -s "$FONTE" ] || { echo "BLOQUEADO: falta $FONTE."; exit 1; }
{
cat <<'CAB'
Diagnóstico MANUAL, passo a passo, SEM hook (sintético, sem dado pessoal). Faça só isto, um passo por vez, e relate no fim, em lista numerada, o que viu em CADA passo, com os textos de aviso ou erro LITERAIS. Regras: não aceite nem execute pesquisa na web nem sugestão do chat; não envie feedback; não compartilhe; não mexa em outros cadernos; não crie hook, e-mail, issue nem grave nada no GitHub.
1) Abra o Gemini Notebook (notebook.google.com) e use a conta andraus.dev@gmail.com. Relate o e-mail selecionado. Se não conseguir selecionar essa conta, PARE e relate CONTA_ERRADA.
2) Crie UM caderno novo chamado diag-salvar-n1e. Relate se ele aparece na lista de cadernos e quantas fontes o cabeçalho mostra.
3) Adicione a fonte por "Texto copiado", colando EXATAMENTE o texto entre os marcadores, sem editar, e clique em "Inserir". Logo depois relate: (a) algum aviso ou erro, literal; (b) onde o texto aparece (lista Fontes? Estúdio > Observação? em outro lugar?); (c) o contador do cabeçalho e o contador do chat.
<<<TEXTO>>>
CAB
cat "$FONTE"
printf '\n<<<FIM DO TEXTO>>>\n'
cat <<'CAB2'
4) Espere 10 segundos sem clicar em nada e relate de novo (a), (b) e (c): o texto continua na lista de fontes?
5) Cole no chat do caderno, exatamente: Quais entes o trecho cita?
   Relate a resposta LITERAL e diga se ela cita o texto como fonte (com referência numerada ou trecho).
6) Responda por último: pelo que você viu, o passo de salvar a fonte teria FALHADO ou funcionou? Em qual passo e por quê? O texto estava na lista de fontes mesmo com o contador do cabeçalho mostrando 0?
CAB2
} > "$OUT"
echo "Pedido gravado em $OUT ($(python -c 'import sys;print(len(open(sys.argv[1],encoding="utf-8").read()))' "$OUT") caracteres)."
if command -v termux-clipboard-set >/dev/null 2>&1; then
  termux-clipboard-set < "$OUT" && echo "Copiado: cole na Zapia."
else
  echo "Sem termux-clipboard-set: use  cat $OUT"
fi
