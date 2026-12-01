# E113 — Guia passo a passo dos atos do proprietário (pedido dele de 01/12/2026)

**Natureza:** guia, só documento; nada executado. Completa o E98. Nunca cole chaves ou tokens no chat. O que **depende de código meu** vem marcado.

## 1. Mesclar um lote (sempre que quiser)
1. Abra o PR no GitHub e confira que a CI (`validate`) está verde **no head** mostrado.
2. Escreva para mim: `Mesclar o PR #<n> no head <8 primeiros caracteres do SHA>`.
3. Confirmo o head e a CI e mesclo (squash). Sem esse pedido não mesclo. Hoje: #253 (rascunho, CI do head a conferir).

## 2. PP-01: rótulo formal da n1e (Termux, só você)
1. No Termux, vá ao clone do repositório e confirme que existe `~/n1/meta.json` e a fonte da n1e (`~/n1/fonte-n1.txt`).
2. Garanta o clone do `entrada` atualizado (`git pull`).
3. Rode: `python scripts/volta_n1.py --entrada <clone do entrada> --meta ~/n1/meta.json --fonte ~/n1/fonte-n1.txt --gates`.
4. Copie **só o veredito e os códigos** da saída para mim (sem texto do Notebook).

## 3. P11: leitura do desempenho real no TEC (só leitura)
1. Diga-me: `Autorizo a leitura do TEC (P11), somente leitura, sem gravar`.
2. Eu planejo a leitura pelo canal; nenhum resultado pessoal vai ao repositório (D-14). Se o TEC pedir login, é com a sua sessão, sem credencial para mim.

## 4. P12: janela do piloto
1. Leia `docs/governanca/ROTEIRO_PJ_JANELA_PILOTO_20261121.md`.
2. Aprove escrevendo o PR e o head (o atalho "Mesclar" **não** vale aqui).

## 5. PEND-05: auditor humano ou de outra família
1. Escolha quem audita (pessoa, ou um modelo de outra família; outra sessão do mesmo modelo não conta como independente).
2. Entregue o escopo: bloco 5 (E71, matriz, gates G5.1 e G5.2) e `docs/governanca/E102*` (reauditoria já aceita por você como segunda leitura).
3. Traga o relatório dele; eu registro como dado e crio os testes dos achados.

## 6. PEND-01: ligar o runner do `entrada` (depende de código meu)
1. **Antes**, preciso ligar o `main()` do runner (lote próprio, ainda não feito). Você não faz nada agora.
2. Quando eu avisar, siga `E100_ROTEIRO_ACAO_ENTRADA_PEND01.md`: confirmar as duas chaves (você relatou que cadastrou; eu não consigo conferir pelo proxy), passar só ao passo do runner, fixar `--validador-sha` e testar com comando sintético sem plano (esperado `GATE_PLANO_AUSENTE`) e com plano válido.

## 7. Colagem única do hook recorrente (decisão de 01/12: depois de ~10 execuções do chamador)
1. Hoje: 1 execução real do chamador (n1k, RECUSADA por conteúdo). Faltam ~9.
2. Quando eu avisar que chegou a hora, gero o texto do hook por código; você cola **uma vez** na Zapia (a única colagem permitida) e eu confiro o que ela gravou lendo de volta.

## 8. ALERTA-DOC-01: conferir DOU e Boletim
1. Abra o consolidado oficial da UFMS e confira se o **Anexo II, p. 14** ainda imprime recurso em 11 e 12/01/2027 antes do resultado em 10/02/2027.
2. Procure no Diário Oficial da União e no Boletim Oficial da UFMS alguma retificação do edital depois de 29/11/2026.
3. Traga-me o link e a página; eu registro com citação. Se não houver retificação, diga "sem retificação conferida em <data>".

## 9. PEND-08 e PEND-09 (decisões rápidas)
- **PEND-09:** responda "manter 0 aprovações de PR exigidas e issues do `entrada` como estão" (é o padrão) ou diga o que mudar.
- **PEND-08:** decida C10, C20 e C27 do contrato do Tutor (hoje "deixar registrado"); dizendo "implementar" eu faço com testes, mas isso mexe em contrato e exige o texto exato no PR.

## 10. PP-12: revogar o anexo de escrita do `entrada`
Só **depois** da Ponte provada. Até lá o anexo **fica**. Quando chegar a hora, a revogação é em Settings do GitHub (aplicativo/anexo da sessão), ato seu.

## Limites
Ordem e esforço são julgamento meu. Não conferi o estado de Settings nem das chaves (proxy bloqueia). Respostas da Zapia seguem autorrelato (B).
