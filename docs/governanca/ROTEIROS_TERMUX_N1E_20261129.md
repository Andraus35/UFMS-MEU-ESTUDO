# Roteiros do Termux e prompts da n1e, reconstituídos do chat (29/11/2026)

> **Atualização (PP-13):** `partes_hook.sh`, `diag_salvar.sh` e `pedido_hook.sh` estão **versionados com testes** em `scripts/termux/` (tamanho e prefixo da rodada saem dos arquivos; o `pedido_hook.sh` é **reconstruído**, o original nunca foi gravado; a pergunta (c) da cópia antiga citava uma frase que não consta do hook). Este documento fica como histórico da n1e; use os scripts do repositório.

**Natureza:** cópia **de segurança** de scripts e prompts que a sessão de 29/11/2026 entregou ao proprietário **só pelo chat**. **Não são código do projeto**: não têm teste no repositório, não foram executados a partir daqui e podem diferir byte a byte do que está no `~/n1` do Termux dele. A versão com teste vira o item **PP-13** da fila (`scripts/termux/partes_hook.sh`). Nenhum contém segredo; todos rodam offline e só leem `~/n1/meta.json`, `~/n1/hook-v6.txt` ou `~/n1/fonte-n1.txt`. **Nunca rodar `prova_n1.sh preparar` depois do `colocar`** (muda nonce e hash).

**Aviso de método (lição desta sessão):** ao gravar texto com acentos graves por heredoc sem aspas, o shell executa o que está entre eles. Gravar documentos com a ferramenta de arquivo, ou usar heredoc com delimitador entre aspas (`<<'EOF'`).

## Ordem usada na n1e (autorrelato do proprietário, capturas de tela)
1. `PERFIL=privado bash scripts/termux/verifica_token.sh` (token `zapia_dados`) e `PERFIL=privado_issues bash scripts/termux/verifica_token.sh` (token `zapia token`): ambos CONFEREM.
2. `N1_PREFIXO=n1e bash scripts/termux/prova_n1.sh preparar`, depois `colocar` (6 gravações conferidas).
3. Sonda de superfície (`~/n1/instrucao-superficie.txt`, braço A) na Zapia: `G0_OFERTA_DE_WEB`.
4. `python scripts/renderiza_hook_n1.py --meta ~/n1/meta.json --saida ~/n1/hook-v6.txt` (3947 caracteres, idêntico ao kit).
5. `bash ~/n1/partes_hook.sh 1`, `2`, `3`: três mensagens para a Zapia criar o hook novo (o chat não aceita colar 4605 caracteres de uma vez). Filtro do hook: `subject_contains` = `[Andraus35/ufms-meu-estudo-entrada] SINAL n1e`.
6. `gh issue create -R Andraus35/ufms-meu-estudo-entrada --title "SINAL n1e" --body "Sinal da rodada n1e (sintetico, sem dado pessoal)."` (**ato do proprietário**, uma vez; já feito: issue #36; não repetir).
7. `N1_PREFIXO=n1e bash scripts/termux/prova_n1.sh conferir`. O rótulo formal (`volta_n1.py --gates`, item PP-01) **não foi rodado**.
8. Diagnóstico manual do Salvar: `bash ~/n1/diag_salvar.sh` (abaixo), sem hook.

## partes_hook.sh (versão que o proprietário rodou; testada aqui com o kit de ensaio: as 3 partes remontam o hook byte a byte)
```bash
#!/data/data/com.termux/files/usr/bin/bash
# Divide o hook da n1e em 3 mensagens para colar na Zapia. Offline; só lê ~/n1/hook-v6.txt.
set -eu
umask 077
N1_DIR="${N1_DIR:-$HOME/n1}"
HOOK="$N1_DIR/hook-v6.txt"
K="${1:-}"
case "$K" in 1|2|3) ;; *) echo "Uso: bash $0 {1|2|3}"; exit 2;; esac
[ -f "$HOOK" ] || { echo "BLOQUEADO: falta $HOOK (rode antes: bash ~/n1/pedido_hook.sh)."; exit 1; }
python - "$HOOK" "$N1_DIR" "$K" <<'PY'
import sys
hook, d, k = sys.argv[1], sys.argv[2], int(sys.argv[3])
t = open(hook, encoding="utf-8").read()
if len(t) != 3947:
    sys.exit(f"BLOQUEADO: o hook tem {len(t)} caracteres; esperado 3947.")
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
3: ("Esta é a PARTE 3/3. Agora MONTE a instrução juntando as partes 1, 2 e 3 na ordem, com UM espaço entre elas, sem acrescentar nem remover nada. "
    "Confira que o texto montado tem exatamente 3947 caracteres. Se não tiver, PARE e relate quantos tem. Se tiver, crie UM hook de Gmail NOVO, de uso único, com as configurações padrão da ferramenta (não envie o parâmetro enabled), "
    "conta de e-mail souza.merchan, filtro senders: notifications@github.com, filtro subject_contains: [Andraus35/ufms-meu-estudo-entrada] SINAL n1e (com ' n1e' no fim), com esse texto montado como instrução. "
    "Depois relate: id, estado (habilitado ou não), o total de caracteres da instrução gravada, os primeiros e últimos 40 caracteres dela, e responda SIM ou NÃO para cada pergunta sobre a instrução gravada: (a) contém a frase 'if none, citacao_trecho stays empty'? (b) contém a frase 'character by character'? (c) contém a frase 'go to the next command'? Não envie e-mail nem abra issue. Se a ferramenta recusar por inscrição idêntica, relate o id citado e PARE."),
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
```

## diag_salvar.sh
```bash
#!/data/data/com.termux/files/usr/bin/bash
set -eu
umask 077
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
```

## Prompts curtos para a Zapia (cada um vira um `printf '%s\n' "..." | termux-clipboard-set`)
- **Consulta de hooks (somente leitura):** "Consulta SOMENTE LEITURA: não altere, não reabilite, não remova, não crie nada, não envie e-mail nem abra issue. Liste TODOS os seus hooks de Gmail com: id, estado (habilitado, desabilitado ou concluído), se é de uso único e se já disparou. Dê atenção ao 4860379b e ao 74931572. O que a ferramenta não mostrar, escreva 'não disponível'."
- **Conferência do hook gravado por citação literal:** pedir os 70 caracteres que começam em `for that name and go` e os 90 que começam em `Copy the answer literally`. No v6 são `for that name and go on. Step 1: GET https://api.github.com/repos/Andr` e `Copy the answer literally. Open ONE citation, if any, and copy it character by character (`. As pontas do v5 e do v6 são **idênticas**: só o meio os distingue.
- **Lição de processo:** colar na Zapia o **conteúdo** do arquivo gerado, nunca o comando de shell; ela tentou executar o comando e falhou por não ter o arquivo.

## Não incluído
O `pedido_hook.sh` (pedido único de 4605 caracteres) **não** foi o usado: a Zapia não aceitou colar de uma vez. Ele só renderiza o hook com `renderiza_hook_n1.py` e monta um cabeçalho de criação; o fluxo real foi o `partes_hook.sh`.
