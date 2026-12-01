# E92 — Promoção da retificação nº 168 a `verified_amendments` (PEND-02; PR #246; 01/12/2026)

**Natureza:** entrega do PEND-02. **A nº 168 foi ADOTADA como retificação verificada por revisão humana; o edital canônico (`EDITAL_UFMS_152_2026.md`, `edital/chunks/`) NÃO foi alterado** e segue com o texto antigo. A adoção é decisão dele: ele **revisou e aprovou os 8 efeitos (E1 a E8) em 30/11/2026** (registro em `memory/PENDENCIAS_ABERTAS.md`).

## O que mudou
| Peça | Mudança |
|---|---|
| `edital/fontes_oficiais.json` | `verified_amendments` passou de `[]` para uma entrada `RET-168` com as evidências da `amendment_policy` (emissor, URL da publicação, data, título, SHA-256 dos bytes, alvo, itens afetados, revisão humana datada) e `adopted_on` 2026-12-01, `canonical_unchanged: true`, `remote_pdf_equivalence: "unverified"` |
| `edital/retificacoes/RET-168.pdf` (novo, 103.657 bytes) | o PDF baixado em 01/12/2026 do portal; **SHA-256 `9f4a9ab3…daec` idêntico ao da leitura de 30/11/2026** (duas leituras do portal, mesmos bytes) |
| `scripts/validate_fontes_oficiais.py` | a adoção só vale se bater com o manifesto da fonte separada (id, hash, efeitos revisados na mesma ordem, itens afetados, publicação, título), com a revisão humana aprovada pelo proprietário e datas em ordem (publicação, revisão, adoção), sem alegar equivalência remota e com o canônico declarado imutável; **encerrar o `ALERTA-DOC-01` agora exige que a retificação declare que o resolve e que a revisão humana cite o alerta** (antes bastava existir a retificação: **buraco achado nos testes adversariais**) |
| `scripts/retificacoes_busca.py` | o status do aviso passou a ser **fail-closed**: `VERIFICADA ... IMUTÁVEL ... não equivalência com o PDF oficial` só se o registro trouxer a adoção íntegra do mesmo id e hash; qualquer dúvida volta ao status PENDENTE ('NÃO incorporada') |
| `edital/INDEX.md`, E72 | texto atualizado; o aviso de divergência (desempate 10.4 e Código de Conduta Ética do Anexo V) **continua** |

## O que NÃO mudou (e por quê)
- **`ALERTA-DOC-01` segue aberto** (p. 13: recurso 11 e 12/01/2027 anterior ao resultado 10/02/2027): a nº 168 **não altera** essas datas (efeito E8 só trata da isenção da taxa). Sem fonte oficial que as altere (PEND-03), o alerta permanece.
- Os índices (`topic_index`, `vagas_index`, `atribuicoes_index`) e os chunks **não foram reindexados**; a busca **avisa** os efeitos com "onde se lê" (E3, E5, E7, E8) e **não** avisa os que só acrescentam texto (E1, E2, E4, E6): limite conhecido (E73).
- `AGENTS.md`, `PRODUCT.md`, `agents/` e `.claude/` não foram tocados.

## Testes adversariais (`tests/test_fontes_oficiais.py`, `tests/test_busca_retificacao.py`, `tests/test_retificacao_edital.py`)
Cada evidência obrigatória removida (10), revisão humana ausente, pendente ou de outro autor, datas fora de ordem, equivalência alegada (`verified`, `True`, `None`), canônico declarado alterado, hash e caminho do PDF (inclusive `../` e outro arquivo), URL fora da lista e domínio falso, divergência com o manifesto (id, efeitos fora de ordem ou incompletos, publicação, título, alvo), canônico declarado como incorporado, alerta encerrado pela nº 168 (com e sem declaração, com revisão que cita ou não o alerta), segunda adoção com o mesmo id e observação positiva sem adoção. O status da busca é conferido em 8 casos de dúvida e em registro ilegível. **22 mutantes** dos validadores e da busca, todos mortos depois de fechar 7 lacunas.

## Limites
O hash prova **os bytes que o portal serviu** (duas leituras idênticas), **não** que sejam os bytes oficiais nem equivalência com o consolidado; o cotejo com o consolidado é por trechos dos efeitos (E72), não um diff completo; a revisão humana é dele e não foi reaudita por terceiro; **o Tutor e o Coach devem continuar avisando a divergência com o canônico** antes de responder sobre desempate e Código de Conduta Ética.
