# E81: protocolo de validação do uso obrigatório de hooks e do canal ponta a ponta (29/11/2026)

**Natureza:** decisão do proprietário (29/11/2026): "não passaremos adiante sem validar o uso de hooks de forma obrigatória, bem como o canal ponta a ponta entre agentes, Zapia e Gemini". Este documento fixa **critérios objetivos** e o **estado real** de cada um. Nada aqui é prova por si só: cada linha só vira VALIDADO com a evidência indicada. Zapia e Notebook são autorrelato (confiança B), conferido por código.

**Regra de avanço:** nenhuma frente nova (PP-14, PP-11, PP-17, PP-10) abre PR enquanto houver gate H ou C em aberto, exceto o próprio trabalho de fechá-los. O merge do #235 continua só por pedido expresso dele.

## Gates do hook obrigatório (Claude Code, `.claude/hooks/canal_obrigatorio.py`, E80)
| Gate | Critério (evidência) | Estado em 29/11/2026 |
|---|---|---|
| H1 | Teste unitário do hook como processo (R1, R2, exceções, falha aberta) | **VALIDADO**: 17 testes, suíte completa verde |
| H2 | **Com o Claude Code real**: o `Stop` entrega `last_assistant_message`, o hook bloqueia (R2) e o harness respeita (o turno continua) | **VALIDADO com o harness real (3 execuções de `claude -p` 2.1.332, 29/11/2026):** `Stop` com `last_assistant_message`, decisão `R2`, turno continuou (`num_turns` 2, 5 e 5; sem bloqueio daria 1) e, na 1ª, um 2º `Stop` com `permite`. Repetível: `python scripts/validar_hooks_harness.py --executar` (custa ~US$ 0,10). **Não vale para ESTA sessão longa:** o Claude Code tira um instantâneo dos hooks no início da sessão, e o hook foi acrescentado depois (21:18); por isso as 2 tentativas ao vivo nela passaram sem bloqueio |
| H3 | **Ao vivo**: R1 bloqueia o fim do turno com resposta da Zapia sem conferência, até o `registro/` existir | **VALIDADO numa sessão real (n = 1), 29/11/2026:** `eng-0019`, a R1 bloqueou o fim do turno e o turno continuou até o `registro/` existir (E82). Antes: a provar com `eng-0018` (resposta `sem registro`, sem R1) |
| H4 | `SessionStart` e `UserPromptSubmit` rodam e imprimem a regra e o estado do canal | **VALIDADO com o harness real (mesmas 3 execuções):** `SessionStart` e `UserPromptSubmit` registrados no diagnóstico. A regra agora também vai a **cada mensagem do proprietário** (`--resumo-curto` no `UserPromptSubmit`), sem depender só do início da sessão. Observável na próxima sessão em `~/.claude/canal_obrigatorio.log` e na linha `[E80 canal-obrigatorio ATIVO]` no contexto |

## Gates do canal ponta a ponta (agentes → Zapia → Gemini → agentes)
| Gate | Critério (evidência) | Estado |
|---|---|---|
| C1 | Zapia executa no Gemini um comando N1 **e** a resposta é conferida por código | **VALIDADO para n = 1 (autorrelato B):** n1f (fonte e questão) e **`n1g` 3 de 3 conferidas pelo N1X** (E65). **Não prova a ponte:** n = 1 por prompt, G4 exige n ≥ 20 |
| C2 | Canal ENG ida e volta sem colagem | **VALIDADO** (autorrelato B): `eng-0016` e `eng-0017` (pedido e issue pelo orquestrador, resposta e `RESP` pela Zapia); anteriores `eng-0005`, `eng-0009` a `eng-0015` |
| C3 | Hook ASK existe na Zapia **e** `eng-0018` respondido e conferido | **VALIDADO** (autorrelato B, conferido por código): hook `5f3b9d88` (3565 caracteres gravados contra 3604 gerados: o marcador `{{credential:…}}` foi consumido; o hook funciona mesmo assim). `eng-0018` aceito em cerca de 1 min. **Resultado:** a resposta foi `sem registro` nos 3 itens: a Zapia **não lembra** da execução que parou, então o ASK não explica o `PROMPT_INVALIDO` |
| C4 | Hook N1X existe na Zapia **e** um comando N1X executado sem colagem e conferido | **VALIDADO** (autorrelato B, conferido por código): hook `6894e510` (3889 caracteres, atualizado depois do defeito do `hash_corpo`) executou `n1g-fonte`, `n1g-contraprova` e `n1g-questao`, cerca de 2 a 3 min cada, todas `CONFERIDA`; registro em `entrada` `ab99d4d` |
| C5 | Rodada em que o **prompt vem do Tutor (agente)**, passa pelo validador e pela caixa, vai pelo N1X, volta e entra no relatório do Tutor e na entrada do Coach (`volta_n1`) | **NÃO VALIDADO**: os prompts da n1f são de `config/propostas_tutor_n1.json` (25/11), não de uma emissão nova do Tutor |
| C6 | O orquestrador é **acordado** pelo `RESP` (rotina E50) e confere sozinho | **PARCIAL (30/11/2026, E83):** o N1X abre `RESP eng-9NNN` (3 de 3 na rodada `n1i`, issues #61, #63, #65; autorrelato B, n = 1). **NÃO observado:** a rotina acordar uma sessão (nenhuma sessão nova apareceu na lista) e, mesmo acordando, ela confere ids de ENG, não a rodada N1X |
| C7 | A contraprova passa: `RESPONDIDO`, "não consta nas fontes", citação vazia | **PASSOU 1 vez (n = 1)** na `n1g-contraprova` pelo N1X; parou com `PROMPT_INVALIDO` na n1f (hook de uso único). Causa da diferença desconhecida; estabilidade não provada |
| C8 | **Ponte provada de modo efetivo, eficaz e eficiente** (pedido do proprietário, 30/11/2026): ciclo ponta a ponta sem colagem; n ≥ 20 por prompt com Wilson ≥ 0,80 e triagem calibrada (rubrica E59); tempo por comando, taxa de paradas e atos do proprietário por rodada dentro de limiares aprovados por ele | **NÃO VALIDADO**: item `PONTE-PROVA` na fila (E85); depende de C5/C6 (feitos), PP-05 e PP-06 (no fim da fila); os limiares de eficiência dependem da decisão dele |

## Limites conhecidos (cada um com o caminho para fechar)
1. **Hooks da Zapia só nascem por colagem do proprietário** (ASK e N1X; a Zapia só cria/atualiza hooks por pedido dele). É o único passo manual permitido pelo hook E80.
2. **Rotina de despertar só reconhece `RESP eng-NNNN`** (texto pinado por hash no E50). O N1X abre `RESP <nome>`. **Decisão do proprietário (29/11/2026): o N1X passa a abrir `RESP eng-NNNN`**, sem mexer na rotina da web; implica mudar o texto do hook N1X (um id de pedido por comando, ligado ao nome do comando) e uma atualização curta do hook `6894e510` na Zapia. Fica no item `CANAL-C5-C6`.
3. **Heurística da R2 do E80** pega as formas comuns de pedir colagem; frase diferente passa.
4. **A Zapia não tem memória da execução que parou**: **confirmado** em `eng-0018` (`sem registro` nos 3 itens). Para diagnosticar paradas, só a tela do caderno (`notebook_relatar_tela`) e as respostas gravadas; o ASK não ajuda.
5. **E-mail do GitHub:** a atividade da própria conta pode não notificar; até aqui funcionou (ENG, SINAL n1f), com 2 de 6 ativações perdidas.
6. **n = 1 por prompt**; G4 exige n ≥ 20 por prompt para liberar qualquer um (PP-05).
7. Anexo do `entrada` ativo com escrita nesta sessão: revogar é ato do proprietário ao fim.

## Ordem para fechar (menor número de atos dele)
1. **H2 agora** (esta sessão, sem ele).
2. **Ele:** criar os hooks ASK e N1X (as mensagens já geradas por `canal_pergunta.py --mensagens` e `canal_n1x.py --prompt-hook`) e trazer o relato (id, recorrência, SIM/NÃO). Eu confiro o relato por código.
3. **Eu:** C3 (`eng-0018`, reenvio da campainha só com o OK dele), depois C4 e C7 (nova proposta do Tutor para a contraprova e `n1g` pelo N1X), depois C5.
4. **Ele:** editar a rotina na web (limite 2) se quiser o despertar também para o N1X.
5. Só com H e C validados: mesclar #235 e abrir PP-14.

## Fechamento da sessão de 29/11/2026 e triagem da próxima sessão
**Provado (autorrelato B, conferido por código):** canal ENG, ASK e N1X sem colagem (exceto criar ou atualizar hooks); `n1g` 3 de 3 conferidas pelo N1X (n = 1). **Não provado:** o hook obrigatório **dentro desta sessão** (instantâneo de hooks no início; vale na próxima) e H3 (R1 ao vivo, só em teste unitário e na fiação); C5 (prompt emitido pelo Tutor ponta a ponta); C6 (despertar pelo `RESP` do N1X); estabilidade (n ≥ 20, PP-05); fidelidade pedagógica.

**Próxima sessão, em ordem:**
1. **Primeiro:** confirmar, **dentro da sessão nova**, que o hook está carregado: a linha `[E80 canal-obrigatorio ATIVO]` aparece no contexto a cada mensagem do proprietário e `~/.claude/canal_obrigatorio.log` ganha linhas `SessionStart`, `UserPromptSubmit` e `Stop`. A fiação já foi provada com o harness real (H2 e H4); o que falta é só ver isso numa sessão que **comece** com o hook no `settings.json`. Se não aparecer, rodar `python scripts/validar_hooks_harness.py --executar` e comparar.
2. Mesclar o #235 (só por pedido expresso dele, citando PR e head, CI verde no head exato); depois o recibo no primeiro commit da tarefa seguinte.
3. C5: nova emissão de prompt pelo Tutor (subagente) passando pelo validador e pela caixa, pelo N1X, até o relatório do Tutor e a entrada do Coach.
4. C6: despertar pelo `RESP` do N1X (editar a rotina na web com PR do texto, **ou** o N1X abrir `RESP eng-NNNN`).
5. PP-14, PP-11 e PP-17 (aprovados), um PR por vez. PP-05, PP-06, P11, P12 e PP-09 dependem dele e de volume.
6. Decisões dele: manter ou desativar o ASK (a Zapia não lembra da execução que parou: `eng-0018`); texto do ASK com 3565 caracteres gravados contra 3604 gerados; limpeza dos cadernos descartáveis; revogar o anexo do `entrada` (ato dele).
**Não vale refazer:** perguntar à Zapia o motivo de uma parada (não lembra).

**Auditoria de fim de sessão (29/11/2026):** `AUDITORIA_FIM_DE_SESSAO_20261129.md` lista 18 achados (o que foi corrigido, o que ficou na fila e o que depende do proprietário) e a ordem que a próxima sessão herda: `CANAL-H3-OBSERVAR` (E82), `CANAL-C5-C6` (E83), depois PP-14, PP-11, PP-17 e PP-10. A fila viva está em `state/WORKFLOW.json`.

## Decisões do proprietário nas perguntas automatizadas de 29/11/2026 (persistidas)
1. **Merge do #235:** ele mandará "Mesclar" citando PR e head; cada commit novo muda o head e exige citar o head novo.
2. **Hook ASK `5f3b9d88`: manter ativo como está.** O texto gravado de 3565 caracteres (contra 3604 validados) fica como divergência conhecida (E79, capacidades da Zapia); o ASK não explica paradas (a Zapia não lembra), serve só a perguntas fechadas.
3. **Despertar (C6): o N1X abre `RESP eng-NNNN`** (limite 2 acima); a rotina da web não é alterada.
4. **PP-14: mascarar só o decorativo.** Os e-mails dentro dos textos funcionais dos hooks colados na Zapia **ficam** e entram numa lista de exceções documentada no E74; mascarar os hooks exigiria nova colagem.
