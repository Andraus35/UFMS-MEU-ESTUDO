# E105 — Textos e contagens corrigidos (AUD-03, G6.3), 05/12/2026

**Registro de engenharia, não contrato.** Lote B6-HIGIENE (PR #266), micro tarefa 1. Cada correção está **travada por teste** (`tests/test_textos_corrigidos_aud03.py`, com contraprova).

| Item da auditoria | O que estava velho | Correção |
|---|---|---|
| SIM-04 (ROADMAP) | "Dez PRs draft/abertos e 22 branches" (texto de 05/11/2026) | Marcado **Superado**: a regra vigente é uma tarefa, uma branch, um PR draft (`single_flow_gate.py`) |
| SIM-05 (ROADMAP) | "Bootstrap de dez arquivos" | Marcado **Superado**: START de estudo 4 arquivos, de engenharia 6; tetos de tamanho em `tests/test_tetos_documentos.py` (E104) |
| E100 | A fonte do horário aparecia como decisão **pendente** | Nota **DECIDIDO** (ele, 01/12/2026; E101): primeira observação do runner; o texto antigo fica como histórico |
| RM-06 x E71 | "102 IDs" e "27 cenários" pareciam divergir | São **contagens diferentes**: 102 critérios GP-0 a GP-5; 27 cenários ponta a ponta (0 PASS, 24 PARTIAL, 3 sem teste) |
| E101 (runner) | `test_command_box_runner.py` com 33 testes | **34** (o teste conta os métodos de verdade e falha se mudar) |

## Limites
- Correção de **texto e contagem**; nenhuma regra, código ou contrato mudou.
- A contagem de testes do runner é travada por teste; se alguém acrescentar um teste, o teste acusa e o E101 deve ser atualizado.
- O E102 também citava a ausência de harness de mutação reproduzível: já existe `scripts/mutar_fluxo_revisao.py` (49 mutantes), mas só para fluxo, delivery_gate e canal; **não** para o restante dos 30, 12 e 13 mutantes antigos.
