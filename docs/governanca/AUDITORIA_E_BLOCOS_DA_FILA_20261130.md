# Auditoria da fila, do ROADMAP e do backlog, e unificação em 5 blocos (30/11/2026)

**Natureza:** auditoria e **plano** (decisão do proprietário de 30/11/2026: unificar as peças soltas, como foi feito com a ponte, em blocos validados inteiros). Não promove status de frente nem homologa nada. Os gates abaixo são **propostas por evidência** (testes, CI, leitura de volta) **a aprovar por ele neste PR**; nenhum limiar numérico foi inventado. O plano mora em `state/BLOCOS.json`; o estado do ciclo continua só em `state/WORKFLOW.json`.

## O que foi verificado (comandos reais)
- `scripts/next_task.py`: 117 itens na fila, **98 feitos**, **19 pendentes**, 14 bloqueados; `RM-09` concentra **96 dos 117** itens (virou balaio).
- O mesmo backlog aparecia em **cinco lugares**: tabela RM-00 a RM-10 e fila SIM do `ROADMAP.md` (55 KB), `work_queue` do `WORKFLOW`, B1 a B7 e S1 a S8 do `PRODUCT.md`, `owner_priorities` (P1 a P12) e o `MAPA_DESBLOQUEIO` de 07/11/2026; e **seis testes** fixavam a fila por listas exatas.
- `ROADMAP.md` com afirmações superadas por `grep`: "permanece `planejado`" (10), "nada foi testado no Notebook" (1), "aprovação expressa pendente" (2), "não observado em Claude Code real" (1), "nada foi executado" (2).
- `WORKFLOW.json` com 62,9 KB para um limite de 63,5 KB; `deferred_pull_requests` com 13 PRs, todos `archived_without_merge`.
- Duplicados: P11 repete o PP-07 e P12 repete o PJ; P1 a P10 estão feitos.
- A ordem aprovada em 29/11 (PP-14, PP-11, PP-17, PP-10) cruzava blocos de frentes diferentes, contra a regra do lote (mesma frente).

## O que foi feito
| Peça | Mudança |
|---|---|
| Blocos | `state/BLOCOS.json`: 5 blocos, cada um com itens, gates por evidência e **entrega de validação do bloco** (E85 a E89); `next_task.py` passou a projetar `blocos` (foco, livres, bloqueados, esperando dependência, validado) |
| Cobertura | os 19 pendentes estão em **exatamente um** bloco (teste sem órfãos e sem duplicados, com contraprovas) |
| Ordem | 4 (Governança e Privacidade), 3 (Fonte e Edital), 5 (Qualidade Adversarial); depois 1 (Ponte) e 2 (Ciclo Real) quando os atos dele chegarem |
| Fila | PP-17 ficou livre depois do PP-14 (aprovado por ele; toca `.claude/`); PP-11 e PP-10 passaram a esperar os blocos (texto do bloqueio) |
| ROADMAP | afirmações superadas **rotuladas** (texto preservado) e uma nota geral após a tabela RM; **nenhum status mudou** |
| Testes | auxiliar único `tests/fila_helper.py` (a expectativa da fila vive só nele); `tests/test_fila_blocos.py` (13 testes) |
| Arquivo | `ARQUIVO_PRIORIDADES_WORKFLOW_20261130.md` com o texto integral dos 3 campos longos encurtados de P1 a P10 |

## Os 5 blocos e seus gates (propostas)
| Bloco | Itens | Validado quando (resumo; texto completo em `state/BLOCOS.json`) | Entrega |
|---|---|---|---|
| **B4 Governança e Privacidade** (RM-00) | PP-14, PP-17, PP-16 | G4.1 zero e-mail pessoal fora de lista fechada de exceções, travado por teste; G4.2 hook e script de perguntas gravam e leem o mesmo estado, visto no `claude` real; G4.3 proteções da `main`, CODEOWNERS e secret scanning conferidos com leitura de volta | E88 |
| **B3 Fonte e Edital** (RM-01) | PP-11, PP-15 | G3.1 retificação nº 168 como fonte separada e cotejo fechado, com testes; G3.2 sonda FAPEC executada na CI e lida de volta | E87 |
| **B5 Qualidade Adversarial** (RM-06, RM-07) | PP-10 | G5.1 cada PASS tem teste canônico ponta a ponta (teste unitário correlato só leva a PARTIAL); relatório sem meta inventada; G5.2 reauditoria independente (sem ela, "executado", não "validado") | E89 |
| **B1 Ponte** (gate C8 do E81) | PONTE-PROVA, PP-01, PP-05, PP-06, PP-12 | efetiva, eficaz (n ≥ 20, Wilson ≥ 0,80, triagem calibrada) e eficiente (limiares aprovados por ele) | E85 |
| **B2 Ciclo Real** (RM-02 a RM-05, RM-08, RM-10) | PJ, RT, CM, ZAPIA-LIGAR, S22-PROVA-MIN, PP-07, PP-08, PP-09 | G2.1 janela do piloto aprovada e fechada; G2.2 leitura real do TEC e do Qconcursos; G2.3 ciclo F1 a F8 com resultado consentido, S22 e CM; G2.4 RM-02 a RM-05, RM-08 e RM-10 só mudam de status com a evidência real | E86 |

**Ajuste em relação ao que propus no chat:** o **CM** (controle de mudança dos contratos em produção, S14-R18) ficou no **B2**, não no B4, porque depende do RT (piloto); o PP-16 (proteções do repositório) ficou no B4.

## O que NÃO foi feito (e por quê)
- `deferred_pull_requests` **não** foi movido: `single_flow_gate.py` e `test_sim09_branch_inventory.py` leem o campo. Fica como está; o encurtamento dele pede mudar o gate (outra frente).
- P1 a P10 **não** saíram do WORKFLOW: os testes de ordem e dependências leem os 10 itens; só 3 campos longos foram encurtados (ganho de ~100 bytes). A folga real do WORKFLOW **não aumentou**: continua apertada (62,9 KB de 63,5 KB). Os blocos foram para `state/BLOCOS.json` justamente para não pesar nele.
- Os 6 testes antigos da fila **não** foram todos substituídos: e52 e retomada passaram a ler `tests/fila_helper.py`; `test_e46`, `test_owner_priorities`, `test_fila_ponte_ponta_a_ponta` e `test_fila_proxima_sessao_20261129` mantêm as suas listas próprias.
- Nenhum gate foi executado: são critérios. Nenhum bloco está validado (nenhuma entrega E86 a E89 existe).

## Não verificado
- Li títulos, dependências, o ROADMAP por trechos e as seções-chave; **não li os 117 itens inteiros** nem todas as especificações; a classificação por bloco é minha, por tema.
- A contagem de afirmações superadas veio de `grep`; rotulei 3 parágrafos específicos e pus uma nota geral para o resto.
- Os gates dos blocos 2 a 5 dependem de atos e acessos dele (leitura do TEC, janela do piloto, acesso às configurações do GitHub, auditor independente) que eu não vi.

## Para ele aprovar neste PR
1. Os 5 blocos e a **ordem** 4, 3, 5 (já aprovados no chat) e o ajuste do CM para o B2.
2. O texto dos **gates** em `state/BLOCOS.json` (propostas por evidência).
3. Que os parágrafos antigos do ROADMAP fiquem **rotulados**, não apagados.
