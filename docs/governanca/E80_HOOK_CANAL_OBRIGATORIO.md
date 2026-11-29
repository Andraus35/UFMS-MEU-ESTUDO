# E80: hook que obriga o orquestrador a usar o canal de engenharia com a Zapia (29/11/2026)

**Natureza:** mudança em `.claude/` (pasta protegida) **por pedido expresso do proprietário** nesta conversa: "se obrigue via hook a usar esse caminho de engenharia agora". Sem esse pedido não se toca `.claude/`. Não altera `AGENTS.md`, `PRODUCT.md`, `agents/` nem contratos de comando.

## O que o hook impõe
Arquivo `.claude/hooks/canal_obrigatorio.py`, ligado em `.claude/settings.json` no **Stop** (síncrono, 15 s, pode bloquear) e no **SessionStart** (`--resumo`). Só **lê**: sem rede, sem token, sem escrita, sem processo filho (teste confere).
- **R1, conferir:** se o clone local do `entrada` tem resposta da Zapia no canal **sem conferência** (`a_conferir` de `canal_engenharia.estado`), o turno não termina. O motivo manda rodar `canal_engenharia.py --conferir <id>` e gravar `registro/<id>.json`. Pedido ainda **aguardando** resposta **não** bloqueia (esperar a Zapia é legítimo).
- **R2, não pedir colagem:** a **última mensagem do turno** não pode mandar o proprietário colar algo na Zapia nem trazer de volta o relato dela. Exceções: (a) a colagem única de **criação de hook** (marcadores `<<<INÍCIO PARTE` ou `INICIO … FIM`), que só ele pode fazer; (b) a linha literal `CANAL_INDISPONIVEL: <motivo>`, para quando o canal realmente não puder ser usado. O motivo do bloqueio manda usar pedido em `comandos/engenharia/pedidos/` + issue `ENG`, `ASK` ou `N1X`.
- **SessionStart:** imprime a regra e o estado do canal (`aguardando_resposta`, `a_conferir`, `parada_ativa`), para a sessão nascer com isso.
- **Falha aberta:** erro, transcript ilegível, JSON ruim ou clone ausente deixam encerrar (sem clone, a R2 ainda vale). `stop_hook_active` verdadeiro também deixa encerrar (sem laço).

## Limites e o que NÃO está provado
1. **Heurística, não prova semântica.** A R2 casa **padrões de frase** ("cole … na Zapia", "traga a resposta da Zapia aqui" e variantes). Uma frase diferente passa. Não impede, por exemplo, pedir a colagem de outro jeito; só pega as formas comuns. O contrário também ocorre: um falso positivo manda reescrever (a saída é a linha `CANAL_INDISPONIVEL:`).
2. **Só vale onde o hook roda:** esta configuração é do projeto; um cliente que ignore o `settings.json` não é obrigado. Não substitui revisão humana. **Não verificado** se a configuração é relida no meio de uma sessão ou só no próximo START.
3. **Autoridade do bloqueio:** o hook é do próprio projeto; o proprietário pode desligá-lo editando o `settings.json` (PR e aprovação).
4. **O canal em si** segue com os limites do E49, E78 e E79 (hooks ENG, N1X e ASK; ativação por e-mail do GitHub; resposta é autorrelato e dado não confiável).
5. A R1 depende do **clone local** do `entrada`, lido sem prova do HEAD remoto.

## Testes
`tests/test_hook_canal_obrigatorio.py` (17 testes, o hook roda como processo com transcript e `entrada` sintéticos): 8 pedidos de colagem bloqueados, conversa comum e menções ao canal passam, as duas exceções, só a última mensagem do turno conta, turno anterior não conta, R1 bloqueia até o registro existir e não bloqueia pedido aguardando, R1 vem antes da R2, sem laço, falha aberta (arquivo ausente, JSON ruim, registro corrompido, clone link simbólico), resumo com e sem clone, ligação no `settings.json` e ausência de rede/escrita/token. Contagem de hooks do Stop atualizada em três testes que fixavam 2 hooks.
