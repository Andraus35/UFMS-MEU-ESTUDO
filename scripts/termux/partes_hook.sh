#!/data/data/com.termux/files/usr/bin/bash
# partes_hook.sh (PP-13): divide o hook do Notebook em 3 mensagens para colar na Zapia (o chat não aceita colar 4000 caracteres de uma vez).
# ATO DO PROPRIETÁRIO, no Termux. Offline; só lê $N1_DIR/hook.txt (gerado por pedido_hook.sh) e $N1_DIR/meta.json (para o prefixo da rodada).
# Versionado a partir da cópia de 29/11/2026 (n1e). Mudanças: o tamanho e o prefixo da rodada saem dos arquivos (antes: 3947 e "n1e" fixos), e as
# perguntas de conferência citam frases que EXISTEM no hook v7 (antes a (c) citava 'go to the next command', que não consta do texto).
# Uso: bash scripts/termux/partes_hook.sh {1|2|3}.   Códigos: 0 ok; 1 bloqueado; 2 uso.
set -eu
umask 077
export PYTHONDONTWRITEBYTECODE=1
N1_DIR="${N1_DIR:-$HOME/n1}"
HOOK="$N1_DIR/hook.txt"
K="${1:-}"
case "$K" in 1|2|3) ;; *) echo "Uso: bash $0 {1|2|3}"; exit 2;; esac
[ -f "$HOOK" ] || { echo "BLOQUEADO: falta $HOOK (rode antes: bash scripts/termux/pedido_hook.sh)."; exit 1; }
[ -f "$N1_DIR/meta.json" ] || { echo "BLOQUEADO: falta $N1_DIR/meta.json."; exit 1; }
python - "$HOOK" "$N1_DIR" "$K" <<'PY'
import json, re, sys
hook, d, k = sys.argv[1], sys.argv[2], int(sys.argv[3])
t = open(hook, encoding="utf-8").read()
if not t or len(t) > 4000:
    sys.exit(f"BLOQUEADO: o hook tem {len(t)} caracteres; o limite é 4000.")
try:
    nomes = sorted(json.load(open(d + "/meta.json", encoding="utf-8"))["itens"])
except (OSError, ValueError, KeyError, TypeError):
    sys.exit("BLOQUEADO: meta.json ilegível ou sem itens.")
m = re.fullmatch(r"([a-z0-9]+)-fonte\.json", next((n for n in nomes if n.endswith("-fonte.json")), ""))
if not m:
    sys.exit("BLOQUEADO: meta.json sem o item <prefixo>-fonte.json.")
prefixo = m.group(1)
cortes = []
for alvo in (len(t) // 3, 2 * len(t) // 3):
    i = alvo
    while i < len(t) - 1 and not (t[i] == " " and t[i - 1] != " " and t[i + 1] not in " \n"):
        i += 1
    if i >= len(t) - 1:
        sys.exit("BLOQUEADO: sem espaço simples onde cortar.")
    cortes.append(i)
partes = [t[:cortes[0]], t[cortes[0] + 1:cortes[1]], t[cortes[1] + 1:]]
assert " ".join(partes) == t, "as partes não remontam o hook"
p = partes[k - 1]
cab = {
1: "Vou te enviar uma instrução em 3 mensagens (PARTE 1/3, 2/3 e 3/3). Nas partes 1 e 2: apenas GUARDE o texto entre os marcadores, sem editar, sem resumir e SEM criar nada. Responda só 'PARTE 1/3 recebida' (ou 2/3). Não faça mais nada até a PARTE 3.",
2: "PARTE 2/3: apenas GUARDE o texto entre os marcadores, sem editar e SEM criar nada. Responda só 'PARTE 2/3 recebida'.",
3: (f"Esta é a PARTE 3/3. Agora MONTE a instrução juntando as partes 1, 2 e 3 na ordem, com UM espaço entre elas, sem acrescentar nem remover nada. "
    f"Confira que o texto montado tem exatamente {len(t)} caracteres. Se não tiver, PARE e relate quantos tem. Se tiver, crie UM hook de Gmail NOVO, de uso único, com as configurações padrão da ferramenta (não envie o parâmetro enabled), "
    f"conta de e-mail souza.merchan, filtro senders: notifications@github.com, filtro subject_contains: [Andraus35/ufms-meu-estudo-entrada] SINAL {prefixo} (com ' {prefixo}' no fim), com esse texto montado como instrução. "
    "Depois relate: id, estado (habilitado ou não), o total de caracteres da instrução gravada, os primeiros e últimos 40 caracteres dela, e responda SIM ou NÃO para cada pergunta sobre a instrução gravada: "
    "(a) contém a frase 'if none, citacao_trecho stays empty'? (b) contém a frase 'character by character'? (c) contém a frase 'No citation is not an error'? (d) contém a frase 'wait 10 s'? "
    "Não envie e-mail nem abra issue. Se a ferramenta recusar por inscrição idêntica, relate o id citado e PARE."),
}[k]
corpo = f"<<<INÍCIO PARTE {k}/3>>>\n{p}\n<<<FIM PARTE {k}/3>>>\n"
msg = (corpo + "\n" + cab + "\n") if k == 3 else (cab + "\n\n" + corpo)
open(f"{d}/mensagem-{k}.txt", "w", encoding="utf-8").write(msg)
print(f"Mensagem {k}/3: {len(msg)} caracteres (parte do hook: {len(p)}).")
print("Primeiros 40 da parte:", repr(p[:40]))
print("Últimos 40 da parte:  ", repr(p[-40:]))
PY
if command -v termux-clipboard-set >/dev/null 2>&1; then
  termux-clipboard-set < "$N1_DIR/mensagem-$K.txt" && echo "Copiada: cole na Zapia."
else
  echo "Sem termux-clipboard-set: use  cat $N1_DIR/mensagem-$K.txt"
fi
