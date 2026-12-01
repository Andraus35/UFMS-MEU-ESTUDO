# E98 — Roteiro único dos atos do proprietário (PEND-04; lote B4, PR #247)

**Natureza:** roteiro, **só documento**. Nada foi executado nem aplicado; cada ato é dele. Ordem: **do mais rápido ao que mais depende de outros**. A fonte do que está aberto é `memory/PENDENCIAS_ABERTAS.md` e a da ordem das tarefas é `state/WORKFLOW.json`; este arquivo só reúne os atos. Nunca colar chaves ou segredos no chat.

## Atos rápidos (um pedido ou uma aprovação)
| # | Ato | Como | Destrava | Limite |
|---|---|---|---|---|
| 1 | **Mesclar o PR do lote** (cada lote) | Pedido expresso citando PR e head, com CI verde no head exato (o atalho "Mesclar" só vale com um único PR aberto e não vale para a janela do piloto) | Próxima frente (PEND-03) | Sem pedido expresso não mesclo |
| 2 | **P11** — leitura do desempenho real no TEC | Pedir a leitura, só leitura e sem gravar (D-14) | Prova o F4; libera PP-08 e PP-09 | Resultados pessoais seguem fora do repositório |
| 3 | **P12** — janela do piloto (PJ) | Aprovar citando PR e head; o atalho "Mesclar" não vale | ZAPIA-LIGAR e ciclo real PP-09 | Roteiro: `ROTEIRO_PJ_JANELA_PILOTO_20261121.md` |
| 4 | **PEND-09** — decisões de governança | Dizer se mantém 0 aprovações de PR exigidas, `require_extra_approval_for_unattributed_changes` e a triagem de issues e branches do `entrada` (hoje: manter 0; issues "não agora") | Fecha PEND-09 | Prioridade P3, sem dano imediato |
| 5 | **PEND-08** — contrato do Tutor | Decidir C10, C20 e C27 (hoje: "deixar registrado") | Implementar com testes | Mexe em contrato do Tutor: texto exato no PR |

## Atos com passos (fora do repositório)
| # | Ato | Passos | Destrava | Limite |
|---|---|---|---|---|
| 6 | **PEND-05** — auditor externo do G5.2 | Indicar quem audita; entregar o escopo do bloco 5 (E71, matriz, gates G5.1 e G5.2) | Validar o bloco 5 (hoje só "executado") | Sem auditor, o G5.2 não fecha |
| 7 | **PEND-01** — chaves do Corretor e ação do `entrada` | Seguir `E100_ROTEIRO_ACAO_ENTRADA_PEND01.md`: gerar as duas chaves (32 bytes ou mais, fora do repositório e de qualquer sessão do modelo), cadastrar como segredo da ação do `entrada`, passar só ao passo do runner, fixar `--validador-sha`, e testar com comando sintético sem plano (`GATE_PLANO_AUSENTE`) e com plano válido | Lote da ligação (runner, documentos de contrato, E71) | Fonte do horário já decidida: primeira observação do runner; E71 segue em 0 PASS até haver chamador real |
| 8 | **PP-01** — rótulo formal da n1e (Termux) | Rotular conforme `ROTEIROS_TERMUX_N1E_20261129.md` | Prova da Ponte | Ponte com n = 1; limiares são dele |
| 9 | **Limiares da Ponte e PP-05** | Definir os limiares (não inventei nenhum) | PONTE-PROVA, G4 (n ≥ 20) | Depende de 2, 3 e 8 |
| 10 | **PP-12** — revogar o anexo de escrita do `entrada` | Só depois da Ponte; até lá o anexo **fica** | Fecha o acesso de escrita aberto | Decisão dele: não antes da Ponte |

## Obrigações permanentes dele (01/12/2026)
- Carregar e provar todos os hooks antes de qualquer trabalho de engenharia; se faltar um, a sessão não escreve no repositório e ele a reabre.
- `entrada` sempre com leitura e escrita (`gh api repos/Andraus35/ufms-meu-estudo-entrada --jq .permissions`).

## Ordem sugerida
1) mesclar o #247 quando pedir; 2) PEND-03 (sem ato dele, salvo conferir bytes da FAPEC); 3) atos 7 e 6 em paralelo, pois são independentes; 4) 2, 3, 8 e 9 em sequência; 5) 10 só ao fim. É **sugestão minha**, não decisão dele.

## Limites
Os "destrava" vêm de `next_task.py` e da fila de 30/11/2026 (`FILA_PENDENCIAS_PRIORIDADE_20261130.md`); a ordem e os esforços são julgamento meu. Não confirmei no `entrada` (privado) nem em Settings o estado atual de cada item.
