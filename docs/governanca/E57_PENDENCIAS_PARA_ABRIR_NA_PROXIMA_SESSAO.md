# E57: decisões, limites e necessidades pendentes, a abrir como perguntas na próxima sessão (28/11/2026)

> **LEGADO (29/11/2026): substituído em grande parte por `E81_PROTOCOLO_DE_VALIDACAO_HOOKS_E_CANAL.md` (triagem da próxima sessão) e pela fila `state/WORKFLOW.json`.** Vários itens abaixo estão feitos ou mudaram (por exemplo A3 e B1, e todo o bloco B depois da n1d a n1g). Use este arquivo só como histórico de perguntas; **não** o trate como estado.

**Natureza:** lista de **pendências**, não contrato nem prova. Pedido do proprietário (28/11/2026): "todas decisões, limites e necessidades que discutimos e que estiverem pendentes devem ser abertas na próxima sessão". **Como usar:** depois do START e do E56 §0, a sessão abre estas pendências com `AskUserQuestion` (até 4 perguntas por rodada, na ordem dos blocos; cada pergunta com a opção recomendada primeiro, marcada "(Recomendado)"), **sem repetir o que `memory/PERGUNTAS.json` já registra como respondido** e sem afirmar nada além do que o E56 e o GitHub mostram. As respostas vão para `memory/PERGUNTAS.json` (`python scripts/registrar_perguntas.py`) e para o HANDOFF.

## Bloco A: fechar o ciclo aberto (abrir primeiro)
| # | Tipo | O que perguntar | Recomendado |
|---|---|---|---|
| A1 | decisão | **FEITO em 28/11/2026 (#223 mesclado, depois #224 a #227).** ~~Mesclar o PR #223~~ (persistência pós-merge: recibo do #222 e ajustes de registro), se ainda estiver aberto? Conferir CI no head exato antes. (O #222, preparo da rodada `n1d`, **já foi mesclado**.) | Mesclar |
| A2 | ato dele | **"Review request" do App Claude** (configurações do GitHub): o que pede? O App no `entrada` supera a P8; aceitar só o necessário ao despertar; reduzir o App ao `entrada` (tirar `Sistema-Operacional-de-Trading--SOT` e `Inteligencia-SOT`) e o escopo `workflows`. | Não aceitar sem ler; reduzir |
| A3 | ato dele | **Revogar o anexo do `entrada`** da sessão (e o `add_repo` se repete na sessão nova). | Revogar ao fim do lote |

## Bloco B: próxima frente (N1) e atos dele
| # | Tipo | O que perguntar | Recomendado |
|---|---|---|---|
| B1 | ato dele | Rodar a **rodada `n1d`** (E48 §"Como rodar"): `N1_PREFIXO=n1d bash scripts/termux/prova_n1.sh preparar` e `colocar`; **FEITO em 28/11/2026 (E48_N1_RODADA_4: `N1_NAO_PROVADO`)**: o hook `2bef6d04` **não existe** na Zapia que recebe o Gmail; foi criado o hook `74931572` (uso único, texto v5) e aberta a issue `SINAL` #35. Próxima: n1e (`N1-RODADA-5`, hook v6), só com a confirmação dele. | Rodar depois do merge do #222 |
| B2 | limite | A fidelidade da contraprova do Notebook (a rodada 1 inventou citação) é **problema separado**: tratar depois da `n1d` ou endurecer os prompts do Tutor? | Depois da `n1d` |
| B3 | decisão | Cadernos de teste do Notebook: há dois "diagnostico-n1-descartavel" (`cff90194` com 2 fontes, `3ed6adfe` com 0): **apagar ou manter**? Nunca "REVISAO UFMS DIREITO ADM" nem "AUDITORIA". | Apagar os dois descartáveis |

## Bloco C: canal de engenharia, rotina e confiabilidade
| # | Tipo | O que perguntar | Recomendado |
|---|---|---|---|
| C1 | decisão | **Rotina grava em branch `claude/…`** (decidido: manter). Reabrir só se os registros órfãos incomodarem: liberar push na `main` só para o `entrada`? | Manter |
| C2 | limite | **Filtro de autor da rotina** existe e está configurado (captura de 28/11), mas **não foi provado** que barra outro autor. Testar com outra conta? | Aceitar o limite por ora |
| C3 | limite | **Ativação perdida do hook de Gmail** (2 de 6 envios; reenvio após ~5 minutos resolveu): medir tempo e perdas nas próximas 10 rodadas antes de mudar o desenho? | Medir e manter o reenvio |
| C4 | limite | A Zapia **grava `items`** (4 de 4) e diz **"sem diferenças" sem conferir**: manter o sinônimo e a conferência por tamanho e trechos? | Manter |
| C5 | decisão | **Quando encerrar o canal**: desligar o hook ENG (`9f622bbf`), desativar a rotina de despertar, fechar em lote as issues `ENG`/`RESP` (#12 em diante) e revogar o token de Issues. | Ao fim da engenharia, não antes |
| C6 | limite | Consumo do **limite diário de execuções** da rotina e do hook: **desconhecido**; cada issue `ENG` e `RESP` gera execução. Acompanhar? | Acompanhar |

## Bloco D: Tutor, Coach e segurança
| # | Tipo | O que perguntar | Recomendado |
|---|---|---|---|
| D1 | decisão | **RODADA-NO-START**: gravar a rodada Tutor–Coach no `entrada` com subagentes reais (hoje só sintética, sem gravação, sem dado real)? | Sim, ainda sem dado real |
| D2 | limite | O resumo do canal no START vem de um **clone local sem prova do HEAD remoto**; o broker **não impede** quem tem credencial direta (limite fundamental do `AGENTS.md`). Algum passo para exigir o broker no runtime? | Registrar o limite; exigir só na implantação real |
| D3 | limite | O hook de perguntas **persiste só se o modelo rodar `registrar_perguntas.py` e comitar**; não há imposição por código. Criar imposição (PR de contrato)? | Manter como instrução |
| D4 | decisão | **E45/D-26**: emendar a D-26 (Notebook só pela Zapia)? O E45 recomenda **não** emendar agora (a API oficial do NotebookLM Enterprise não documenta pergunta ao caderno) e exige **verificar a elegibilidade da conta** (conta de trabalho com licença). | Não emendar; verificar elegibilidade |
| D5 | decisão | Boas práticas de 17/11 **não aplicadas**: *secret scanning* e *push protection* no repositório público; proteção da `main` com `CODEOWNERS` ativo e 0 aprovações (item **CM**). | Ativar secret scanning e push protection |

## Bloco E: piloto e estudo (bloqueados por ele)
| # | Tipo | O que perguntar | Recomendado |
|---|---|---|---|
| E1 | ato dele | **PJ** (janela do piloto, citando PR e head), consentimento v4 e `ZAPIA-LIGAR`; a P9 dos tokens consta como feita (validade 31/07/2027 por relato). **RM-08** e **RM-10** seguem bloqueados: faltam resultado real consentido, persistência provada na janela e reauditoria independente. | Manter bloqueados até ele decidir |
| E2 | ato dele | **S22-PROVA-MIN**: só com a frase "Criar a tarefa S22" e um horário. Nenhuma tarefa agendada é criada sem isso. | Aguardar a frase |
| E3 | decisão | 523: reconciliar os específicos (137 contra 187) e a frase de encerramento "finalizar estudos" (E3 da fila). | Decidir quando o piloto se aproximar |

## Regras para a sessão
- Uma pergunta aberta só **aguarda** resposta; **não** vira ação sem ela. Atos "dele" não são executados pela sessão.
- Pendência que o proprietário responder deve sair desta lista no mesmo PR que registrar a resposta; a lista **não** repete decisões já tomadas (ver `memory/PERGUNTAS.json` e o E56 §0 a §5).
