# E118 — Frente B9: fluxo de estudo (TEC) e revisão (Gemini Studio) com medição dos formatos, 02/12/2026

**Estado: PROPOSTA PERSISTIDA, NADA APROVADO.** Registro de engenharia, não contrato. Pedido do proprietário em 02/12/2026; ele pediu depois **"usar o que já temos, sem duplicar nem adicionar ambiguidade"**. Esta versão **substitui** a primeira do mesmo dia, que duplicava mecanismos existentes (ver "Correções"). Nenhum arquivo de contrato (`PRODUCT.md`, `agents/`, `config/agent_command_schema.json`, `config/rotina_instrucoes.json`, operações do canal, `S10`, `S14`) foi tocado. Tudo o que vem da Zapia é autorrelato (B).

## Requisitos do proprietário (resumo fiel)
1. **NEC-FLX-1 — Fases, não alternativas:** estudo no **TEC Concursos**, revisão no **Gemini Notebook**; a fase define a ferramenta, o Tutor não escolhe entre elas.
2. **NEC-FLX-2 —** Na revisão, **só os recursos da aba Studio** (nunca o chat comum). O Tutor escolhe o tipo e o formato a partir do conteúdo estudado e dos resultados do TEC, sem inventar resultado nem deduzir desempenho sem evidência; diz o que falta.
3. **NEC-FLX-3 — Testar e medir** quais formatos funcionam melhor, sem concluir por uma tentativa nem pela preferência declarada.
4. **NEC-FLX-4 —** Mensagens da rotina **só no app Zapia**. Estudo: link "Estudar questões" (`https://www.tecconcursos.com.br/`). Revisão: "Fazer revisão" (`https://notebook.google.com/`). Sem prometer botão nem deep link do Studio sem verificação.
5. **NEC-FLX-5 —** A mensagem diz se é estudo ou revisão; na revisão separa **fato registrado** de **interpretação pedagógica**; sem evidência o formato é hipótese a testar.
6. **NEC-FLX-6 — Máxima (a mesma de 19/11/2026):** LLM livre na cognição, entrega só por gate determinístico, **na construção e principalmente na execução real**; e **nenhum bloco começa sem o anterior testado e validado**.

## Auditoria de reaproveitamento (o que já existe × o que é novo)
| Achado | O que o projeto já tem (usar) | Delta real (único trabalho novo) |
|---|---|---|
| **ACH-FLX-1** Fases estudo e revisão | S1 (Método 4.2, revisão em 7, 15 e 30 dias, D-11), `pending_cadernos` e `pending_reviews` no `CURRENT.json`, `study_plan.py`, `notebook_prescriber.py` (caderno do TEC), S15 e S16 (fluxo e entrega diária), `entrega_diaria.py` | só a regra "fase determina a ferramenta", calculada por código sobre essa projeção |
| **ACH-FLX-2** Revisão só no Studio | S10 e D-23/D-26 (Notebook como ferramenta do Tutor, **por chat**, `enviar_prompt_notebook`), `review_provenance.py` (material de revisão: rascunho, verificado, entregue; o Notebook só gera rascunho) | **S10 não cobre o Studio**: precisa de emenda da S10 e de operação nova no canal (contrato). O ciclo rascunho → verificado → entregue de `review_provenance.py` vale para o item gerado no Studio |
| **ACH-FLX-3** Escolha do formato | `evidence_projection.py` (níveis E0 a E4), S17-R16 (códigos do Coach, inclusive `FMT` dependência de formato, `GSS`, `HCF`, `STB`, `COG`), S2 (decisões do Tutor) | **só a tabela evidência → formato** (não existe) |
| **ACH-FLX-4** Testar e medir | **S18-R9** (eficácia só com medida; avaliação N-of-1; efeito é hipótese, S13-R10), S12 (recuperação espaçada até um critério), S11 (piloto) | desenhar o experimento **como N-of-1 da S18-R9, com o formato como intervenção**; o n mínimo é decisão dele |
| **ACH-FLX-5** Mensagens só no app | **S14-R15** (diária do Coach: no máximo uma mensagem por dia, só com atividade pendente, no app, bloqueada até `AUTORIZO`; lembretes de revisão a partir da projeção), S8, S19, E117 | só corrigir os hooks N1X já colados (dizem "notification"): nova colagem dele |
| **ACH-FLX-6** Link e botão | **S14-R8** (URL só de lista fechada), `canal_engenharia.HOSTS_OK` (`notebook.google.com` e `tecconcursos.com.br` já permitidos), S19 | **botão não verificado** (nenhuma evidência); alternativa: link clicável num `LEMBRETE`; teste de renderização com ele |
| **ACH-FLX-7** Dados do TEC via Zapia | S9, `CONTRATO_ENTREGA_DESEMPENHO_TEC_20261118`, `tec_export_converter.py`, `gp1_ingestion.py`, operações `tec_listar_cadernos` e `tec_estrutura_caderno` | exportação real (ato dele); campos por questão e tempo **não previstos** no contrato |
| **ACH-FLX-8** Gates de entrega na execução | **regra de 19/11/2026**, S14-R1, R5 (envelope tipado: ORIENTACAO, RECOMENDACAO_CADERNO, LEMBRETE, COMANDO, PROMPT_NOTEBOOK), R8, R9, R11, R17, `delivery_gate.py`, `command_box`, `notebook_response_check.conferir`, `tool_gateway` | **nenhum princípio novo.** A revisão pede, no máximo, um tipo de envelope novo (ex.: `RECOMENDACAO_REVISAO`), que é **emenda da S14-R5** (aprovação dele) |
| **ACH-FLX-9** Validação entre blocos | AGENTS.md (lote e merge), `state/BLOCOS.json` (`validacao`, `gate`, `depende_de_blocos`), `next_task.blocos_status` (validado = arquivo existe), as validações E87 e E88 citam **cada gate** do bloco | **lacuna real:** nada impede um bloco ativo com dependência não validada → `scripts/bloco_ordem_gate.py` (genérico, todos os blocos) |

## Correções feitas nesta versão (o que eu tinha duplicado ou deixado ambíguo)
1. A "máxima" e a matriz de gates S1 a S5 **repetiam** a regra de 19/11/2026 e a S14: removidas; o plano agora **aponta** para a S14, o `delivery_gate.py` e os módulos existentes, e só os gates de **construção** de cada bloco ficam em `BLOCOS.json`.
2. **Lote × bloco:** o modelo vigente é "um bloco é um lote" (AGENTS.md e `regra_do_lote`). Os quatro "lotes" viraram **quatro blocos** com a estrutura existente: `B9A`, `B9B`, `B9C`, `B9D` (`depende_de_blocos` em cadeia, um `validacao` por bloco, um PR cada). Cada um tem 1 item planejado (FLX-A a FLX-D), nome mantido.
3. **Rótulos:** as decisões dele eram "D1 a D6", que **colidiam** com D1 a D3 da S20 e com os D-nn do `PRODUCT.md`: agora **DEC-FLX-1 a DEC-FLX-6**, e o ato dele entra no mecanismo que já existe (`owner_priorities`, item **P13**).
4. **Gate:** `lote_validacao_gate.py` (recibo, decisões e matriz próprios) foi **substituído** por `bloco_ordem_gate.py`, que só cobre a lacuna real, reusa a convenção existente (validado = arquivo de validação que cita cada gate) e vale para **todos** os blocos.
5. Não há mais "gate de execução novo por saída do LLM" no plano: a execução real já é a S14 (`delivery_gate`); o que a frente cria de novo (tabela de formato, regra do experimento, renderização da mensagem) **entra como envelope e gate da S14**, em B9B, nos gates do bloco.

## Ligação das necessidades e dos achados à leitura dos agentes
Pelo mecanismo que já existe (`config/session_routes.json`, executado por `scripts/session_route.py`; prova bytes e ordem, **não** a compreensão do LLM):
- **Cobertura:** cada **NEC-FLX-n** (requisitos) e cada **ACH-FLX-n** (achados da auditoria) aparece em **pelo menos um gate** de `B9A` a `B9D` (`[cobre: ...]` em `state/BLOCOS.json`) e em `cobre` do item; também `PTE-10` (esquema fechado, DEC-FLX-5) e `PTE-14` (notificação e hook só-app). `tests/test_cobertura_b9.py` reprova ID sem destino ou destino inexistente.
- **Agente construtor** (rota `engineering`): lê `state/WORKFLOW.json` (ato **P13**), roda `EN8B` (`bloco_ordem_gate.py --check`), `EN9` (`next_task.py`, que projeta os blocos B9) e consulta `EN11` (este documento, antes de criar qualquer mecanismo), `EN12` (S14 e `delivery_gate`) e `EN13` (ordem e cobertura dos blocos).
- **Agentes do run efetivo** (rota `study`, Tutor e Coach): leem `ROADMAP.md` e `memory/HANDOFF.md` (parágrafo da frente B9, marcado como proposta) e recebem `ST10` (**aviso permanente: proposta, não vigente**; vale o contrato atual) e as consultas `ST11` (S14), `ST12` (S18, N-of-1), `ST13` (S10, contrato vigente do Notebook) e `ST14` (este documento).
- **Por que o aviso:** o runtime não pode agir sobre proposta não aprovada; **só depois das DEC-FLX** (e da emenda da S10 e da S14-R5 que ele aprovar) o fluxo passa a valer e o aviso `ST10` é retirado. `AGENTS.md`, `PRODUCT.md` e `agents/` **não** foram alterados: a ligação é por rota de leitura, não por mudança de contrato.

## Fluxo proposto (delta sobre o existente)
- **Fase por código:** estudo se há caderno pendente; revisão se há revisão vencida (7, 15 e 30 dias, D-11) ou erro recorrente justificado.
- **Formatos que ele mostrou (celular, 02/12/2026; interface em português: "Estúdio"):** Resumo em Áudio, Apresentação, Resumo em Vídeo, Mapa mental, Relatório, Cartões didáticos, Teste, Infográfico. "Tabela de dados" (citada pelo Google) **não apareceu**; a lista final vem da Zapia. O Estúdio só gera depois de haver fontes no notebook.
- **Fontes do Studio:** texto oficial e notas do Tutor; **nunca** texto de questão nem comentário do TEC (S14-R8 e `texto_de_questao` já filtram).
- **Escolha do formato:** tabela fixa evidência → formato com justificativa por linha; sem evidência = "hipótese a testar" (S18-R9, S13-R10).
- **Medição:** N-of-1 (S18-R9): rodízio de formatos entre tópicos de dificuldade parecida; medida principal = teste de recuperação **no TEC** (questões novas do mesmo tópico) em 7, 15 e 30 dias; o "Teste" e os cartões do Studio **não** são a medida principal. Registrar formato, tópico, nível de partida, tempo e tentativas (relato dele). Mínimos para afirmar algo: **proponho e ele aprova**. **Limite grave:** a prova objetiva é em 17/01/2027 (46 dias em 02/12/2026): cabe no máximo um ciclo de 30 dias; resultado **indicativo**, com confundidores (tópico, exposição prévia, tempo de estudo, efeito do próprio teste).
- **Dados do TEC:** previstos no contrato atual por assunto (código, profundidade, título, questões, acertos, erros, peso, recorte, pontuação declarada, totais); **resolução por questão, tipo de erro e tempo não estão previstos**: a exportação real responde. Resultados individuais **não podem ser gravados** nem no repositório privado pela política atual: decisão dele (DEC-FLX-2).
- **Botão e deep link:** sem evidência de botão na Zapia (repositório e web); deep link do Studio **não verificado** (Google só descreve link de compartilhamento por item, que exige notebook compartilhado; o canal proíbe compartilhar). Alternativa: `LEMBRETE` com link clicável, com teste sintético que ele observa.

## Blocos (um por vez, cada um testado e validado antes do próximo)
| Bloco | Item | Só começa com |
|---|---|---|
| `B9A-FLUXO-ESPECIFICACAO` | FLX-A: emendas propostas (S10, S14-R5 se necessário), especificação do fluxo e da medição, tabela de reaproveitamento; **só texto** | #255 mesclado e DEC-FLX-1 e DEC-FLX-6 respondidas |
| `B9B-FLUXO-GATES-CODIGO` | FLX-B: código offline com dados sintéticos: seletor de fase, tabela evidência → formato, mensagem como envelope da S14, análise do experimento | B9A **validado** e DEC-FLX-5 (PTE-10) |
| `B9C-FLUXO-STUDIO-CANAL` | FLX-C: duas operações do Studio no canal, um teste real, mensagem com link no app | B9B **validado**, DEC-FLX-3 e DEC-FLX-4, colagem do hook só-app |
| `B9D-FLUXO-MEDICAO-DADOS` | FLX-D: exportação do TEC, guarda dos resultados, execução do experimento | B9C **validado**, DEC-FLX-2 e a exportação do TEC |

## Garantia determinística da ordem
`scripts/bloco_ordem_gate.py --check` (também em `tests/test_bloco_ordem_gate.py`, que roda na CI): (1) **bloco ativo** (o `scope` do `state/WORKFLOW.json` cita `Lote B<n>`) só com **todos os blocos de que depende validados**; (2) **bloco validado** exige o arquivo de validação **que cita cada gate** do bloco (convenção já usada em E87 e E88) e **dependências validadas**; (3) o `scope` ativo não cita bloco inexistente. **Limites:** prova ordem, presença e citação; **não prova** que a CI foi verde (é do `single_flow_gate --remote`), nem que a validação é boa, nem a execução real do gate. O merge continua só por pedido dele.

## Decisões dele pendentes (rótulo DEC-FLX; ato P13 em `owner_priorities`)
DEC-FLX-1 aprovar o rumo e a ordem dos blocos B9A a B9D. DEC-FLX-2 onde guardar resultados individuais para medir. DEC-FLX-3 aprovar as operações do Studio no canal (contrato). DEC-FLX-4 autorizar a mensagem sintética de teste com link no app. DEC-FLX-5 aprovar o PTE-10 (esquema fechado com fato registrado e interpretação) e a colagem do hook só-app. DEC-FLX-6 destino da amostra do chat (n = 10, G4): teste técnico da ponte, fora da revisão.

## Fontes consultadas (pesquisa de 02/12/2026, sem dado pessoal)
`https://blog.google/innovation-and-ai/models-and-research/google-labs/notebooklm-video-overviews-studio-upgrades/`, `https://workspaceupdates.googleblog.com/2026/03/new-ways-to-customize-and-interact-with-your-content-in-NotebookLM.html`, `https://support.google.com/notebooklm/answer/16757456`, `https://www.mobiletime.com.br/noticias/03/06/2025/zapia-conecta-whatsapp/`. Nada disso confirma botões na Zapia nem deep link do Studio.
