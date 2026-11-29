# E81: protocolo de validação do uso obrigatório de hooks e do canal ponta a ponta (29/11/2026)

**Natureza:** decisão do proprietário (29/11/2026): "não passaremos adiante sem validar o uso de hooks de forma obrigatória, bem como o canal ponta a ponta entre agentes, Zapia e Gemini". Este documento fixa **critérios objetivos** e o **estado real** de cada um. Nada aqui é prova por si só: cada linha só vira VALIDADO com a evidência indicada. Zapia e Notebook são autorrelato (confiança B), conferido por código.

**Regra de avanço:** nenhuma frente nova (PP-14, PP-11, PP-17, PP-10) abre PR enquanto houver gate H ou C em aberto, exceto o próprio trabalho de fechá-los. O merge do #235 continua só por pedido expresso dele.

## Gates do hook obrigatório (Claude Code, `.claude/hooks/canal_obrigatorio.py`, E80)
| Gate | Critério (evidência) | Estado em 29/11/2026 |
|---|---|---|
| H1 | Teste unitário do hook como processo (R1, R2, exceções, falha aberta) | **VALIDADO**: 17 testes, suíte completa verde |
| H2 | **Ao vivo**: uma mensagem final com pedido de colagem é **bloqueada** pelo harness e o motivo volta à sessão | **A PROVAR agora** (teste com frase sentinela, abaixo) |
| H3 | **Ao vivo**: R1 bloqueia o fim do turno com resposta da Zapia sem conferência, até o `registro/` existir | A provar quando a próxima resposta da Zapia chegar (`eng-0018`) |
| H4 | O SessionStart imprime regra e estado do canal na próxima sessão | A provar na próxima sessão (a configuração é lida no início) |

## Gates do canal ponta a ponta (agentes → Zapia → Gemini → agentes)
| Gate | Critério (evidência) | Estado |
|---|---|---|
| C1 | Zapia executa no Gemini um comando N1 **e** a resposta é conferida por código | **PARCIAL**: n1f (E65): fonte e questão conferidas, contraprova `PARADO` `PROMPT_INVALIDO`; **n=1, não prova a ponte** |
| C2 | Canal ENG ida e volta sem colagem | **VALIDADO** (autorrelato B): `eng-0016` e `eng-0017` (pedido e issue pelo orquestrador, resposta e `RESP` pela Zapia); anteriores `eng-0005`, `eng-0009` a `eng-0015` |
| C3 | Hook ASK existe na Zapia (relato com id, recorrente, 3604 caracteres, SIM/NÃO certos) **e** `eng-0018` respondido e conferido | **NÃO VALIDADO**: sem resposta em mais de 8 min; criação não confirmada |
| C4 | Hook N1X existe na Zapia (3852 caracteres, recorrente) **e** um comando N1X executado sem colagem e conferido por `canal_n1x.conferir_rodada` | **NÃO VALIDADO**: hook não confirmado |
| C5 | Rodada em que o **prompt vem do Tutor (agente)**, passa pelo validador e pela caixa, vai pelo N1X, volta e entra no relatório do Tutor e na entrada do Coach (`volta_n1`) | **NÃO VALIDADO**: os prompts da n1f são de `config/propostas_tutor_n1.json` (25/11), não de uma emissão nova do Tutor |
| C6 | O orquestrador é **acordado** pelo `RESP` (rotina E50) e confere sozinho | A provar: o título `RESP eng-NNNN` do ASK é aceito pela rotina; o `RESP <nome>` do N1X **não é** (limite abaixo) |
| C7 | A contraprova passa: `RESPONDIDO`, "não consta nas fontes", citação vazia | **NÃO VALIDADO**: parou com `PROMPT_INVALIDO` na n1f; causa desconhecida |

## Limites conhecidos (cada um com o caminho para fechar)
1. **Hooks da Zapia só nascem por colagem do proprietário** (ASK e N1X; a Zapia só cria/atualiza hooks por pedido dele). É o único passo manual permitido pelo hook E80.
2. **Rotina de despertar só reconhece `RESP eng-NNNN`** (texto pinado por hash no E50). O N1X abre `RESP <nome>`. Fechar exige PR do texto da rotina **e** edição dela na web pelo proprietário. Alternativa sem mudar a rotina: o N1X passar a abrir `RESP eng-NNNN` com um id de pedido próprio.
3. **Heurística da R2 do E80** pega as formas comuns de pedir colagem; frase diferente passa.
4. **A Zapia pode não ter memória da execução que parou** (o ASK pode voltar `sem registro`).
5. **E-mail do GitHub:** a atividade da própria conta pode não notificar; até aqui funcionou (ENG, SINAL n1f), com 2 de 6 ativações perdidas.
6. **n = 1 por prompt**; G4 exige n ≥ 20 por prompt para liberar qualquer um (PP-05).
7. Anexo do `entrada` ativo com escrita nesta sessão: revogar é ato do proprietário ao fim.

## Ordem para fechar (menor número de atos dele)
1. **H2 agora** (esta sessão, sem ele).
2. **Ele:** criar os hooks ASK e N1X (as mensagens já geradas por `canal_pergunta.py --mensagens` e `canal_n1x.py --prompt-hook`) e trazer o relato (id, recorrência, SIM/NÃO). Eu confiro o relato por código.
3. **Eu:** C3 (`eng-0018`, reenvio da campainha só com o OK dele), depois C4 e C7 (nova proposta do Tutor para a contraprova e `n1g` pelo N1X), depois C5.
4. **Ele:** editar a rotina na web (limite 2) se quiser o despertar também para o N1X.
5. Só com H e C validados: mesclar #235 e abrir PP-14.
