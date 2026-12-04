# E124 — Limites de tamanho elevados por decisão do proprietário, 02/12/2026

**Registro de engenharia, não contrato.** Pedido dele em 02/12/2026: "Subir os limites do handoff e outros docs já esgotados". Medi o consumo de cada limite antes de mudar e **só subi os que estavam esgotados**; os números novos são **escolha minha, ajustável por ele** (não são medida).

## Medição (02/12/2026, antes da mudança)
| Documento ou limite | Tamanho | Limite | Folga | Estado |
|---|---|---|---|---|
| Bloco de retomada do `memory/HANDOFF.md` (posição do ponteiro E52, teste do E52) | 4177 caracteres no estado limpo; passou de 4500 três vezes nesta frente | 4500 caracteres | ~7% | **esgotado** |
| `PRODUCT.md` (gate `product_gate.py` e 5 testes) | 39.671 B (38,7 KiB) | 40 KiB (40.960 B) | 1.289 B | **esgotado** |
| `memory/HANDOFF.md` inteiro (orçamento do teste) | 50.833 B | 60 KiB | 10,6 KiB | não esgotado |
| `state/WORKFLOW.json` (guard de folga do E92) | 54.592 B | 62 KiB menos 800 B | 8,1 KiB | não esgotado |
| `ROADMAP.md` e qualquer documento no START (broker `agent_entrypoint`) | 58.464 B (ROADMAP) | 64 KiB por documento | 7,0 KiB | **89%**; limite do START **não alterado** |
| `AGENTS.md` (gate) | 11.693 B | 24 KiB | 12,6 KiB | não esgotado |
| `memory/PENDENCIAS_ABERTAS.md` | 60.424 B | **sem teto** | n/a | cresce sem limite (AUD-02) |

## O que mudou
- **Bloco de retomada do HANDOFF: 4500 para 7000 caracteres** (`tests/test_e52_retomada.py`; regra de visibilidade no começo do arquivo). Mantida a regra de que o ponteiro do E52 aparece antes dos blocos antigos.
- **`PRODUCT.md`: 40 KiB para 48 KiB** (`scripts/product_gate.py` `MAX_BYTES` e os 5 testes que repetiam o 40 KiB: E1, E2, E4, E26). Nada foi acrescentado ao `PRODUCT.md` agora; só o teto subiu.

## O que NÃO mudou (e por quê)
- **O limite de 64 KiB por documento do START** (`agent_entrypoint`, `test_handoff_orcamento`, `test_workflow_format`): é decisão antiga dele de não subir; ROADMAP está em 89% e é o próximo a esgotar. Subir esse limite aumenta o que todo agente lê no START (já cerca de 223 KB no START de engenharia, achado AUD-02): **depende de decisão dele**, e a alternativa é o arquivamento do AUD-02.
- Os limites que ainda têm folga (HANDOFF inteiro, WORKFLOW, AGENTS).
- `memory/PENDENCIAS_ABERTAS.md` segue **sem teto**; os tetos dos três documentos (AUD-02) continuam sendo proposta minha com aprovação dele antes de gravar.

## Limites desta mudança
Subir um teto não reduz o consumo: o START lê mais bytes quando o documento cresce. Os novos tetos são margem, não folga permanente (o HANDOFF e o PRODUCT voltam a esgotar no ritmo de crescimento atual, cerca de 1 a 2 KiB por sessão).

## Adendo (02/12/2026, depois da pergunta automatizada): limite de documento do START sobe de 64 para 96 KiB
Ele escolheu **"Subir o limite de 64 KiB"**. **O número (96 KiB, +32 KiB) é proposta minha; ele não o informou**, ajustável. O que mudou: `scripts/agent_entrypoint.py` (o broker recusa documento do START acima de 96 KiB; antes 64) e `tests/test_handoff_orcamento.py` (limite do broker 96 KiB; **orçamento do HANDOFF 92 KiB**, mantida a folga de 4 KiB; antes 60 KiB).
- **O que NÃO mudou de propósito:** a política de tamanho do `state/WORKFLOW.json` (guard de folga do E92, 62 KiB menos 800 B; está em 53 KiB, não esgotado) e os testes que a repetem; `AGENTS.md` (24 KiB); `memory/PENDENCIAS_ABERTAS.md` segue sem teto; `.claude/context-guard.json` ainda cita "60 KiB" para o HANDOFF (arquivo protegido, não toquei; a instrução fica conservadora).
- **Efeito:** o ROADMAP (58,4 KB) passa de 89% para 61% do limite; o HANDOFF (50,8 KB) tem 41 KiB de orçamento. **Isso não reduz o que o START lê**: só dá espaço para crescer. O AUD-02 (arquivar e propor tetos) continua valendo.
- **Limite da prova:** o broker confere o tamanho **depois** de conferir o hash do START (mudança de arquivo é recusada antes), então o limite de 96 KiB só é testado pelo texto-fonte (`test_handoff_orcamento`), não por um documento real acima de 96 KiB.
