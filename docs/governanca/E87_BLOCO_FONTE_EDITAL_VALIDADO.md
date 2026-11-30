# E87: bloco 3 (Fonte oficial e edital) validado inteiro, 30/11/2026

**Natureza:** entrega de VALIDAÇÃO do bloco `B3-FONTE-EDITAL` de `state/BLOCOS.json` (decisão dele de 30/11/2026: blocos validados inteiros). O bloco só vale como validado com esta entrega **e** com evidência em cada gate. **Não é homologação do harness** nem prova que o edital do repositório esteja correto: valida que a retificação nº 168 está registrada como fonte separada e verificável, que a sonda foi provada na CI e que a busca avisa a divergência. Lote: PR #241, três micro tarefas, uma por vez, mais o arquivamento prévio de títulos do WORKFLOW.

## Gate por gate
| Gate | Item | Entrega | Evidência |
|---|---|---|---|
| **G3.1** retificação nº 168 como fonte SEPARADA e cotejo do consolidado fechado, divergência com página e trecho, com testes | `PP-11` | `E72_INCORPORACAO_RETIFICACAO_168.md`, `edital/retificacoes/` (6 páginas literais, manifesto com hashes e 8 efeitos), `scripts/retificacao_edital.py` | `tests/test_retificacao_edital.py` (19, com contraprova); hashes dos PDFs iguais aos do E61 em 29/11; os 8 textos novos constam no consolidado oficial (cotejo por trechos); canônico com o hash de blob registrado; CI do head `3245e06`: verde |
| **G3.2** sonda FAPEC executada na CI com a conclusão lida de volta; mudança observada registrada, nunca presumida | `PP-15` | `E75_PROVA_SONDA_FAPEC_NA_CI.md` e `E75_EVIDENCIA_SONDA_20261130.json` | `workflow_dispatch` autorizado por ele; execução 46443642620 `success`, JSON lido do log (`no_change_observed_on_single_page`); histórico lido dos logs mostra `needs_manual_review` em 25 e 28/11 |
| **G3.3** (proposto, a aprovar por ele) a busca avisa todo resultado de texto retificado, com teste e contraprova | `BUSCA-RETIFICACAO` | `E73_BUSCA_COM_RETIFICACAO.md`, `scripts/retificacoes_busca.py`, gancho em `scripts/search_edital.py` | `tests/test_busca_retificacao.py` (15): varredura de todos os chunks, aviso só nos quatro corretos, manifesto ilegível avisa em vez de calar, páginas sem retificação saem idênticas |

## O que o bloco NÃO prova (limites)
- **Edital:** o canônico **continua com o texto antigo** (Resolução nº 426, ordem antiga de desempate, cronograma antigo); a divergência é **avisada**, não corrigida, por decisão dele. `verified_amendments` segue vazio: a adoção normativa exige revisão humana, que ele adiou.
- **Fonte:** o hash prova os bytes que o portal serviu, **não** a equivalência com o PDF oficial; o cotejo com o consolidado é por trechos, **não** um diff completo; não foram consultados Boletim nem DOU; pode haver outras retificações fora da página lida.
- **`ALERTA-DOC-01`** (datas de recurso e resultado da heteroidentificação) **continua aberto**: a nº 168 não o altera; ele decidiu manter aberto e avisar.
- **Sonda:** lê **uma página**; não prova ausência de retificação em outras fontes; o motivo do retorno a `success` em 29/11 é inferência; n = 1 disparo manual.
- **Busca:** efeitos que só acrescentam texto (E1, E2, E4, E6) **não geram aviso**; os índices não foram reindexados; a busca avisa, não rankeia o texto da retificação.
- O bloco não valida a Ponte, o Ciclo Real nem a qualidade adversarial (blocos 1, 2 e 5).

## Decisões e atos que sobram para ele (nenhum valor foi inventado)
1. **Aprovar o gate G3.3** (proposto por mim a pedido dele de 30/11).
2. **Revisão humana da retificação** (promover ou não a `verified_amendments`): adiada por ele.
3. **Merge do #241:** só por pedido expresso dele citando PR e head, com CI verde nesse head exato.
4. Atos antigos que seguem dele: Code Owners com bypass e Dependabot (Settings), revogar o anexo do `entrada` (só depois da Ponte), P11, P12, PP-01, limiares da Ponte e PP-05.
