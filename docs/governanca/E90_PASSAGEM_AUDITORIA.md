# E90: passagem entre sessões só depois de AUDITORIA por código (item PASSAGEM-AUDITORIA), 30/11/2026

**Natureza:** entrega do item `PASSAGEM-AUDITORIA` (pedido do proprietário de 30/11/2026; gate G4.4 do bloco 4 em `state/BLOCOS.json`). Antes, o guard de contexto só **mandava** persistir e **selava** o prompt de start validando a forma (3 seções, tamanho, fatos do git). Agora o selo e o fim do turno dependem de verificações por código. **Não toca** `agents/`, `AGENTS.md`, `PRODUCT.md`; toca `scripts/claude_context_guard.py` e `.claude/context-guard.json` por pedido expresso dele.

## O que mudou
| Peça | Comportamento |
|---|---|
| `scripts/passagem_auditoria.py --check` | Quatro fases, só leitura: **docs** (bootstrap de engenharia, `single_flow_gate`, `governance_sync_gate`, `doc_cohesion`, `roadmap_gate` com código 0 e ponto de retomada do HANDOFF citando o PR ativo do WORKFLOW), **persistencia** (registro `memory/PENDENCIAS_ABERTAS.md` com as seções 1 a 4, atualizado neste ciclo, cada linha RESOLVIDO/FEITO com evidência, todo item aberto de `state/BLOCOS.json` no WORKFLOW ou no registro), **saneamento** (árvore limpa, upstream existente, nenhum commit local não enviado), **prompt** (aponta para o registro; toda sigla citada em `## Pendências` existe no registro, no WORKFLOW ou no ROADMAP). Saída 0 aprova, 2 reprova com linhas `FALHA <fase>: ...`. |
| `seal_gates` (chave do `.claude/context-guard.json`) | `claude_context_guard.py seal` roda cada gate **depois** da checagem de forma e **antes** de gravar; o prompt vai por stdin. Qualquer falha: `RECUSADO`, código 3, nada gravado, estado não selado (o Stop continua bloqueando). Só aceita `python3 scripts/<arquivo> ...` dentro do projeto, sem shell; qualquer outra forma é recusada sem executar. |
| `entregar_prompt_no_chat` | Regra permanente dele (30/11): o Stop só libera depois que o **início e o fim** do prompt selado (100 caracteres normalizados cada) aparecem em blocos de **texto** do assistente no turno atual; o comando de selo, resultado de ferramenta e turno anterior não contam; novo selo exige nova entrega. Respeita `max_stop_blocks` (nunca prende a sessão). |
| `scripts/validar_hooks_sessao_harness.py --executar passagem \| passagem-recusa` | Rodada com o `claude` real (fora da suíte; custa tokens). |

## Testes (cada regra com contraprova)
`tests/test_passagem_auditoria.py` (42): registro ausente, seção faltando, registro não atualizado no ciclo (e a data de hoje salvando), RESOLVIDO sem evidência, item aberto esquecido, árvore suja/arquivo só no container, commit não enviado, sem upstream, fora de repositório, prompt sem registro, sigla desconhecida (e a mesma sigla fora de Pendências que não conta), gate reprovado, HANDOFF sem o PR ativo, os cinco gates reais passando neste repositório, CLI (códigos 0 e 2, fase inválida, JSON); no guard: gate aprova e recebe o prompt, gate reprova e nada é gravado nem selado, `seal_gates` com `bash -c`, `../`, caminho absoluto e `python -c` recusados **sem executar** (arquivo-sentinela não criado), gate ausente, retrocompatibilidade sem `seal_gates`, Stop bloqueia até o prompt aparecer no chat, prompt só dentro do comando de selo ou de turno anterior não conta, re-selo exige nova entrega, limite de bloqueios. `tests/test_validar_hooks_sessao_harness.py` ganhou a avaliação pura da rodada real. `tests/test_e12_hook_geral.py` passou a travar também as duas chaves novas.

## Evidência com o `claude` real (`E90_EVIDENCIA_PASSAGEM_20261130.json`)
- **passagem:** o gate rodou no selo, o prompt selado aponta para o registro e o Stop reconheceu a entrega no chat (`entregue`), `stop_blocks` 0.
- **passagem-recusa** (o modelo não sabia da regra): o **primeiro selo foi recusado** (`FALHA prompt: o prompt não aponta para memory/PENDENCIAS_ABERTAS.md`), o modelo corrigiu, selou e colou o prompt: o caminho de recusa funciona com o modelo real.
- Duas tentativas descartadas, com causa registrada: defeito do validador (o Bash do modelo gravou o selo no `~/.claude` real; corrigido e limpo) e guard não armado por medição antes do primeiro `usage` (pedido passou a ter duas chamadas).

## Limites (honestos)
- A auditoria prova **presença, consistência e estado do git**, **não** que o registro seja verdadeiro ou completo (o modelo o redige): um item sumido do registro **e** do WORKFLOW passa. A cruzada de siglas pega o que o prompt cita; não pega o que ele omite.
- A entrega no chat é heurística (início e fim do prompt normalizados); um modelo que parafraseie o prompt é bloqueado por falso negativo até `max_stop_blocks`.
- **Não observados:** o Stop bloqueado por falta de entrega **com o modelo real** (só prova sintética), o Stop no limite real de 50% de uma janela de 1M e a entrega do prompt selado a uma sessão nova (E84); n = 1 por modo.
- `seal_gates` é lido do `.claude/context-guard.json` **do projeto**: quem altera esse arquivo altera o gate (CODEOWNERS e revisão humana valem; não há proteção de branch comprovada, PP-16).
- A auditoria **do repositório real** exige árvore limpa e enviada: o fim de sessão deve persistir (commit e push) **antes** de selar.
