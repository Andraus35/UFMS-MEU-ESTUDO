# E114 — B1-PONTE-5: 3 execuções reais do chamador e PTE-05 (ordem com hash), 02/12/2026

Lote B1-PONTE-5 (PR #255). **Registro de engenharia, não contrato.** Autorrelato da Zapia (confiança B); n pequeno; nada aqui libera o G4.

## Execuções reais do chamador (uma por vez, intervalo mínimo de 300 s respeitado pelo decisor)
| Rodada | Comando | eng-id | Resultado | Veredito da rodada |
|---|---|---|---|---|
| n1l | contraprova | eng-9007 | CONFERIDA | PRONTO_PARA_O_TUTOR |
| n1m | questao | eng-9008 | PARADO `SALVAR_FALHOU` (ambiente), conferência PARADA_REGISTRADA | N1_NAO_PROVADO |
| n1n | fonte | eng-9009 | CONFERIDA | PRONTO_PARA_O_TUTOR |

- O chamador (`python scripts/ponte_chamador.py --entrada <clone> --efetivar`) escolheu os prompts pela regra do decisor (alternando), gravou só o comando escolhido, abriu a issue N1X, esperou `RESP <eng-id>` e conferiu por código. Registros no `entrada`: n1l a n1n (último commit `1b3d798`). Sem dado pessoal.
- **Contabilidade após as 3 (`ponte_ativacao_fria.py`):** n = 13; OK 8, CONTEUDO 2, AMBIENTE 3 (CONTA_ERRADA 1, SALVAR_FALHOU 2). Por prompt (falhas/n): contraprova 0/4, fonte 3/5, questão 2/4. Por posição: 1ª = 4/7, 2ª = 0/3, 3ª = 1/3.
- **Leitura honesta:** a hipótese de ativação fria continua **não refutada e não provada** (posição e prompt seguem confundidos; n pequeno). A fonte continua sendo o prompt com mais falhas de conteúdo (2 de 5). O G4 segue **não liberado** (n alvo 20 por prompt; contraprova 4, fonte 5, questão 4 contados).

## PTE-05: ordem com hash e hook recorrente derivado por código (`scripts/ponte_ordem.py`, `tests/test_ponte_ordem.py`)
- `criar_ordem` (ordem VIGENTE para UM comando, janela de 60 a 3600 s, `ordem_sha256` sobre o JSON canônico), `validar_ordem` (forma, hash, estado, janela, parada, `eng_id` repetido, comando já respondido), `conferir_janela` (a resposta precisa cair na janela) e `renderizar_hook` (texto de 3629 caracteres, abaixo dos 4000, determinístico, falha fechada).
- 11 testes (24 subtestes): contraprovas para cada motivo de recusa, adulteração de qualquer campo, janela esticada com hash refeito, texto sem marcador solto nem segredo, limite de 4000 aplicado.
- **Limite herdado do N1X (importante):** o hook **não calcula hash nem data**. Ele só confere por texto (parada ausente, `estado` VIGENTE, `hash_corpo` igual ao do recibo, resposta ainda inexistente). A janela e o `ordem_sha256` são conferidos **por código, depois**. O hash é integridade, não autenticidade. A ordem não dá mais autonomia que o N1X de hoje (as duas dependem do orquestrador vivo para gravar a ordem).
- **Não ativado.** A colagem única do hook é ato dele (ele aprovou antecipá-la). O modelo do hook está no código e não nos modelos versionados de `agendar_rotina` (que ficam intactos); falta a ordem real no `entrada` e a ativação.

## Próximo
Mensagem diária simulada pelo N1X; subagents sintéticos Tutor, Coach e Auditor; achados viram itens de tratamento em `state/BLOCOS.json`.
