# E126 — Guia passo a passo dos dois atos dele (Termux), 04/12/2026

**Registro de engenharia, não contrato.** Pedido dele em 04/12/2026: passo a passo guiado, preferindo o Termux, para (A) colar o hook N1X só-app e (B) liberar o repositório de dados ao aplicativo Claude GitHub. Reaproveita o fluxo do `E113` (clone do repositório no Termux). A sessão **não** vê o celular dele: os comandos abaixo são para ele rodar.

> **Regra dele (05/12/2026): todo comando vem com o diretório incluso (`cd ...`).** No Termux o repositório fica em `~/UFMS-MEU-ESTUDO` (E113).
> **Atalho (05/12/2026):** `cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_dele.sh hook` faz os passos 1 a 3 abaixo (atualiza, gera e separa as 3 mensagens, copia uma por vez com Enter) e `cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_dele.sh dados` confere o repositório de dados e mostra o passo de acesso. O script **não cola, não envia e não grava nada no repositório** (`tests/test_termux_atos_dele.py`).

> **Enquanto o #258 não for mesclado (05/12/2026):** o script e o texto só-app do hook estão na **branch** `ccr-d4d7c432-uuwyac`, não na `main` (o `git pull` da `main` não os traz; erro "No such file or directory"). Use uma cópia da branch sem mexer no seu clone:
> `cd ~/UFMS-MEU-ESTUDO && git fetch origin ccr-d4d7c432-uuwyac && git worktree add ~/ufms-b9c origin/ccr-d4d7c432-uuwyac`
> e depois `cd ~/ufms-b9c && bash scripts/termux_atos_dele.sh hook --sem-pull`. Para atualizar a cópia mais tarde: `cd ~/ufms-b9c && git fetch origin ccr-d4d7c432-uuwyac && git checkout --detach origin/ccr-d4d7c432-uuwyac`.

## A. Hook N1X só-app (PTE-14; três mensagens para a Zapia)
**Por que:** o hook `6894e510` ainda manda "uma notificação neste chat", e a última saiu por WhatsApp (autorrelato, E117). O texto novo (3935 caracteres, derivado por código) manda avisar **só neste chat do app**. Colar é a única colagem permitida (E80).
1. **Atualizar o clone e gerar as mensagens** (Termux):
   ```
   cd ~/UFMS-MEU-ESTUDO && git pull
   python scripts/canal_n1x.py --mensagens-atualizar 6894e510 > ~/msgs.txt
   python - <<'PY'
   import pathlib
   h = pathlib.Path.home()
   partes = (h / "msgs.txt").read_text(encoding="utf-8").split("\n=====\n")
   for i, p in enumerate(partes, 1):
       (h / f"m{i}.txt").write_text(p, encoding="utf-8")
   print([len(p) for p in partes])
   PY
   ```
   Esperado: três números (as três mensagens), por volta de 1700, 1400 e 2500.
2. **Copiar uma mensagem por vez.** Com Termux:API: `termux-clipboard-set < ~/m1.txt`. Sem Termux:API: `cat ~/m1.txt`, selecionar tudo e copiar.
3. **No app da Zapia**, nesta ordem, **uma mensagem por vez**: cole `m1.txt`, espere "PARTE 1/3 recebida"; cole `m2.txt`, espere "PARTE 2/3 recebida"; cole `m3.txt` (a Zapia monta o texto e atualiza o hook).
4. **Não traga a resposta dela para cá.** Só me diga **"colado"** (ou o que deu errado). Eu rodo **uma execução real** do chamador e você me diz **só** onde a notificação chegou: no **app** ou no **WhatsApp**. É assim que eu leio de volta sem você copiar relato da Zapia.
5. Se a Zapia não conseguir atualizar, ela deve dizer o motivo literal e **não** recriar o hook; me diga o motivo.

## B. Acesso ao repositório de dados (DEC-FLX-2)
**Por que:** a sessão só enxerga `UFMS-MEU-ESTUDO` e `ufms-meu-estudo-entrada`; sem acesso não consigo auditar o `ufms-meu-estudo-dados`. **Só leitura, sem habilitar nenhuma escrita** (a flag `personal_results_writes_enabled` fica `false`).
1. **Conferir que o repositório existe e é privado** (Termux, com `gh` autenticado): `gh api repos/Andraus35/ufms-meu-estudo-dados --jq '{private,visibility}'`. Esperado: `private: true`. Se der 404, o repositório não foi criado (D-01: a criação é ato dele); me avise.
2. **Dar acesso ao aplicativo Claude GitHub** (isto é no navegador, o Termux não faz): abra `https://github.com/apps/claude/installations/select_target`, escolha sua conta, em **Repository access** acrescente `ufms-meu-estudo-dados` (ou "All repositories" se preferir) e salve. Se o aplicativo já estiver instalado, é `Settings > Applications > Installed GitHub Apps > Claude > Configure`.
3. Me avise **"acesso liberado"**. Eu tento anexar em modo **leitura**, rodo só as verificações que o projeto já tem (privado, destino fixo, token separado da S7-R3) e registro o que achar. **Não habilito escrita**: isso é decisão separada (S7-R11).
4. **Não coloque token nem credencial no chat.** O acesso é do aplicativo, não de token.

## Limites
Não verifiquei nada disso no celular dele. O guia depende do clone dele estar em `~/UFMS-MEU-ESTUDO` (E113). A leitura de volta do hook é pela execução real do chamador e pela observação dele, não por um relato copiado.
