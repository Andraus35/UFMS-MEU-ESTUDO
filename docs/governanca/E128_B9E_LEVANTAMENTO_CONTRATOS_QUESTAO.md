# E128 — B9E: levantamento dos contratos e filtros do texto de questão (G9E.1), 05/12/2026

**Registro de engenharia, não contrato. Nada foi aplicado.** Levantamento por leitura (grep) em 05/12/2026 para a DEC-FLX-7 (enunciado e alternativas literais de questão de prova de banca, vetando comentário do professor, mapas, comentários de alunos e vídeos do TEC). **Cada arquivo abaixo só muda com aprovação expressa dele, um por vez.**

| # | Arquivo | Onde veta hoje | Observação |
|---|---|---|---|
| 1 | `PRODUCT.md` | linha 49 ("texto integral de questões ou comentários de professores" em lugar nenhum); PR-005 (linha 104) | decisão nova D-nn; arquivo de contrato |
| 2 | `docs/especificacoes/S10_NOTEBOOK_TUTOR.md` | S10-R3 (proibido texto integral de questão) e Emenda C1 (reformulado, chave `enunciado`/`questao` proibida) | S10-R4 (fonte só pública e oficial) a conferir |
| 3 | `docs/especificacoes/S14_RUNTIME_OPERACIONAL.md` | S14-R8 (nenhuma entrega leva enunciado) | exceção exata: só no Notebook, nunca repositório público nem saída externa |
| 4 | `agents/TUTOR.md` | regra 9 (campos reformulados), regras 14, itens de Google e web | |
| 5 | `agents/COACH.md` | regra 12 e consulta web | |
| 6 | `agents/ZAPIA.md` | "nem texto integral de questão" | |
| 7 | `guardrails/` | a conferir (`CORE.md`, `SOURCES.md`) | |
| 8 | código `scripts/agent_commands.py::texto_de_questao` | usado em `fluxo_revisao`, `tutor_coach_handoff`, `volta_n1`, `zapia_entrega`, `rodada_tutor_coach` e `notebook_prompt_validator` | não é arquivo de contrato, mas é gate; mudança com contraprova e mutantes |

**Achado herdado:** `fluxo_revisao.renderizar_mensagem` não aplica o marcador `enunciado:`.

**Riscos a pesar por ele (não decididos):** condições do TEC para o uso do texto e direitos das provas; o repositório é público (questão nunca pode ir a ele); o Notebook pode gerar áudio e vídeo sobre texto de questão sem verificação por código; "reformulado" não é verificável por código (S10 Emenda C1).

**Andamento (05/12/2026):** arquivo 1 (`PRODUCT.md`) **aprovado por ele e emendado** (nova D-33; linha 49 e PR-005 ajustadas); o comportamento vigente segue vetado nos arquivos 2 a 8 até cada um ser aprovado e mudado. Arquivo 2 (`S10`) **aprovado por ele e emendado** (nova S10-R14, sem mudar código; `tests/test_spec_s10.py` com contraprova de que `texto_de_questao` ainda veta). Arquivo 3 (`S14-R8`) **aprovado por ele e emendado** (exceção só ao Notebook; o `delivery_gate` segue recusando enunciado em mensagens e envelopes; contraprova em `tests/test_spec_s14.py` e `tests/test_delivery_gate.py`). Arquivo 4 (`agents/TUTOR.md`) **aprovado por ele e emendado** (regra 15 e dois apontamentos; `tests/test_agents_questao_literal.py`; o código ainda veta). Arquivos 5 a 7 (`agents/COACH.md` regra 13, `agents/ZAPIA.md` regra 10, `guardrails/SOURCES.md` item 6a) **aprovados por ele e emendados** (ele aprovou os quatro restantes de uma vez em 05/12/2026). **CORREÇÃO DE PASSAGEM (medida, 05/12/2026):** as emendas que escrevi antes diziam que o código "ainda veta" texto literal no caminho ao Notebook. **Isso estava impreciso:** o `notebook_prompt_validator` já aceita texto nos campos da Emenda C1 e **não distingue literal de reformulado**; ele recusa a chave `enunciado`/`questao`, questão fora desses campos e comentário de professor. O que continua vetando é o `delivery_gate`/`texto_de_questao` em mensagens e envelopes. Os textos da S10-R14, S14-R8 e dos perfis foram corrigidos, com `tests/test_agents_questao_literal.py::test_estado_medido_do_validador_do_prompt`. **O que falta no arquivo 8 (filtro de código):** a **identificação da prova (banca, ano, cargo) não é conferida por código**; torná-la campo fechado e obrigatório mudaria o texto canônico, o hash e o esquema de comando: decisão de desenho dele.
