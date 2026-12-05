# E104 — Tetos de tamanho e arquivamento (AUD-02, G6.2), 05/12/2026

**Registro de engenharia, não contrato.** Lote AUD-02-TETOS (PR #264), bloco B6. Números **propostos por mim e aprovados por ele** em 05/12/2026 antes de gravar.

## O que foi feito
| Documento | Antes (bytes) | Teto aprovado | Depois (bytes) |
|---|---|---|---|
| `memory/PENDENCIAS_ABERTAS.md` | 75.862 | 45.000 | 42.666 |
| `memory/HANDOFF.md` | 52.800 | 30.000 | cerca de 19.000 |
| `ROADMAP.md` | 58.464 | 50.000 | 47.460 |

- **Arquivamento sem perda de texto** em `docs/arquivo/` (`HANDOFF_ARQUIVO_20261205.md`, `PENDENCIAS_ARQUIVO_20261205.md`, `PENDENCIAS_ARQUIVO_20261205_B.md`, `ROADMAP_ARQUIVO_20261205.md`): cada trecho foi movido como estava e o documento de origem aponta o destino. Foram movidos o estado de saída de 17/11 e a retomada da persistência (HANDOFF), as passagens de 01/12 a 05/12 (PENDENCIAS, sem as obrigações permanentes) e registros históricos (ROADMAP).
- **Teto por teste:** `tests/test_tetos_documentos.py` recusa documento acima do teto, confere que o destino existe e é apontado, e que o START ficou menor (contraprova do teto incluída). Os testes que checam conteúdo histórico leem o documento **mais** o arquivo (`tests/arquivo_helper.py`).
- O START de engenharia (HANDOFF, ROADMAP e PENDENCIAS são lidos inteiros nos três documentos) ficou com **cerca de 109 KB no conjunto dos três, contra 187 KB**.

## O que NÃO foi feito
- **Leitura seletiva por código do HANDOFF e do ROADMAP (escolha dele)** **não foi implementada**: o `bootstrap.py` e o broker continuam lendo e conferindo os arquivos inteiros, e mudar isso mexe no contrato de START do `AGENTS.md` (aprovação expressa por arquivo). O ganho real deste lote vem dos tetos; a leitura seletiva fica como passo próprio.
- O teto vale por **bytes**, não prova que o texto restante seja o mais útil.
- Texto arquivado não está mais no START: quem precisar do histórico lê `docs/arquivo/` sob demanda.
