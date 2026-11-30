# E82: hook obrigatório do Claude Code (E80) observado numa sessão longa, H3 (29/11/2026)

**Natureza:** entrega do item `CANAL-H3-OBSERVAR` (frente canal ENG). Fecha o gate **H3** do E81. A Zapia e o Notebook são autorrelato (confiança B); o que é do Claude Code (o hook disparar e bloquear) foi **observado nesta sessão** e conferido no registro de diagnóstico `~/.claude/canal_obrigatorio.log`. Nada aqui prova a ponte Tutor → Zapia → Gemini → Coach.

## O que foi observado (sessão iniciada em 29/11/2026, UTC 23:30)
1. **Hook carregado desde o início da sessão.** A linha `[E80 canal-obrigatorio ATIVO]` apareceu no contexto na mensagem do proprietário, e o log ganhou `SessionStart` e `UserPromptSubmit` às 23:30:34Z. Isso fecha a dúvida da sessão anterior (o instantâneo de hooks só valia para sessões novas): **numa sessão que começa com o hook no `settings.json`, ele vale**.
2. **R1 ao vivo (H3).** Pedido `eng-0019` (`notebook_listar`, `entrada` `cb18a49`) + issue `ENG eng-0019` (#52). A Zapia respondeu em cerca de 70 s (`entrada` `4d3de43`; resposta com 7 itens, `RESPONDIDO`). Com a resposta no clone local e **sem** `registro/eng-0019.json`, tentei encerrar o turno **sem conferir**. O hook **bloqueou**: o turno continuou com a mensagem `há resposta da Zapia SEM conferência (eng-0019)` e o log ganhou a linha `Stop` com `decisao: R1` (23:32:54Z, evento com `last_assistant_message`). Depois conferi por código (`canal_engenharia.py --conferir eng-0019`: `ACEITA`, eco do `pedido_sha16` conferido), gravei `registro/eng-0019.json` e li de volta (`cmp`, `entrada` `main`).
3. **Condição da R1 que o teste revelou:** a R1 lê o **clone local** do `entrada` (`UFMS_ENTRADA_CLONE` ou `/home/user/ufms-meu-estudo-entrada`). A resposta chegou ao remoto primeiro; o hook só viu a pendência depois de o clone ser atualizado (`git pull --ff-only`). Ou seja, **sem o clone sincronizado a R1 não enxerga a resposta**. Isso é limite do desenho (o hook é offline, sem rede), não defeito.
4. **Efeito colateral observado:** nesta sessão há também um hook de ambiente "entrega final" (não é do repositório; mensagem `Entrega final NÃO está de pé`) que bloqueou o mesmo `Stop` por branch sem remoto e por suíte sem veredito (tempo esgotado). É independente do E80 e **não foi investigado** aqui.

## Estado dos gates (E81)
| Gate | Estado depois desta entrega |
|---|---|
| H1 | VALIDADO (testes unitários) |
| H2 | VALIDADO com o harness real (E81) |
| **H3** | **VALIDADO numa sessão real (n = 1)**: `eng-0019`, R1 bloqueou e o turno continuou |
| H4 | VALIDADO com o harness real e **observado nesta sessão** (`SessionStart`, `UserPromptSubmit`, `Stop` no log) |

## O que NÃO está provado
- **n = 1**: um bloqueio de R1; não prova que bloqueia sempre (por exemplo com vários ids pendentes ou com `stop_hook_active`).
- **R2 não foi observada ao vivo** (só harness e testes); continua heurística de frases.
- O hook bloqueia o *fim do turno*; não impede outra ferramenta de agir antes.
- O conteúdo da resposta da Zapia (lista de cadernos) é autorrelato B: não foi checado contra a tela do Notebook.
- A ponte Tutor → Zapia → Gemini → Coach segue não provada (C5, C6, n ≥ 20).
- A leitura do log depende de `~/.claude/` desta sessão cloud: não persiste no repositório; a evidência persistida é este documento, o registro do canal e o `entrada`.

## Próximo
`CANAL-C5-C6` (E83), na mesma frente do canal; depois PP-14, PP-11, PP-17 e PP-10, um PR por vez.
