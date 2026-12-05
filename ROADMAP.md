# ROADMAP — UFMS MEU ESTUDO

<!-- GOVERNANCE-CHECKPOINT:START -->
## Checkpoint vigente

- Repositório: Andraus35/UFMS-MEU-ESTUDO.
- Último merge comprovado: PR #263; SHA 5a944d5582e69bc02dd40e8eaa566101f626f572
- Frente ativa: **RM-09 / PR #264**; branch `ccr-d4d7c432-uuwyac`; base main; fase review.
- Fonte operacional única: `state/WORKFLOW.json`.
- **Próxima tarefa: RM-08**; a entrega formal RM-08 continua bloqueada até os gates precedentes serem avaliados.
- CURRENT permanece E0, zero eventos/resultados; PROGRESS intocado.
- Persistência pessoal desabilitada; sem dados pessoais nem credenciais no repositório. Zapia, Notebook, hook de Gmail e `entrada` não são declarados implantados por este checkpoint: só constam como autorrelato conferido por código, e o que não foi conferido fica registrado como não verificado no HANDOFF.
- Gates e hooks locais: o resultado vale só para a sessão que os executou e fica registrado no commit e na CI; este checkpoint não afirma execução nem a dispensa. A CI não substitui hooks locais.
<!-- GOVERNANCE-CHECKPOINT:END -->

## Frente ativa × próxima tarefa

RM-08 é a próxima tarefa FORMAL (bloqueada): faltam resultado real consentido (piloto), persistência provada na janela e reauditoria independente. A frente ativa em RM-09 é a fila de gaps de 21/11/2026 (`work_queue` de `state/WORKFLOW.json`), que avança sem depender desses atos do proprietário. As duas coisas não se contradizem: o checkpoint acima aponta a próxima tarefa formal, e o WORKFLOW diz o lote em andamento.


## Histórico — checkpoints substituídos

> **CHECKPOINT HISTÓRICO — main@05b00079794fabf97672baf68821893; PR #53 / RM-08-PREP integrado.** Último merge comprovado: PR #53; SHA 05b00079794fabf97672baf68821893feb730af2. Frente ativa única: **RM-08-PREP / PR #54**, branch `fix/governance-idle-state-20261106`, fase review, exclusivamente para máquina de estados pós-merge, gates e sincronização documental. Próxima tarefa: RM-08, ainda bloqueado; não iniciar sem avaliação formal. CURRENT permanece E0, zero eventos/resultados.


> **CHECKPOINT HISTÓRICO — main@7df4b8fff8d8ed76096d33edb6474808fb2e34ca; PR #52 / RM-08-PREP integrado.** Último merge comprovado: PR #52; SHA `7df4b8fff8d8ed76096d33edb6474808fb2e34ca`. Frente ativa única: **RM-08-PREP / PR #53**, branch `fix/governance-post-merge-sync-20261106`, fase `review`, exclusivamente para fechamento documental pós-merge e gate determinístico de sincronização. Próxima tarefa prevista: RM-08, ainda `bloqueado`; não iniciar sem nova validação dos bloqueadores. `state/CURRENT.json` permanece E0, zero eventos/resultados.
**Versão:** 1.0 · **Referência:** 04/11/2026 · **Repositório:** `Andraus35/UFMS-MEU-ESTUDO`  
**Objetivo:** orientar o harness de estudos por questões dos cargos UFMS 523 (Gestão Pública) e 324 (Assuntos Estudantis). Documento de planejamento; não aprova software, PRs, gates ou escrita pessoal.

## Autonomia cognitiva e gates proporcionais

**Diretriz do proprietário (04/11/2026):** uso pessoal; Zapia é a interface pretendida de comunicação. O Tutor e o Coach têm liberdade para raciocinar, escolher intervenções, adaptar métodos e elaborar orientações, sem solicitar aprovação humana para cada mensagem. A liberdade cognitiva não equivale a acesso irrestrito a credenciais, arquivos ou serviços.

- **ORIENTACAO (efeito NONE):** explicações, diagnósticos, feedback, planejamento adaptativo e mensagens informativas podem ser entregues automaticamente ao estudante depois do gate de evidência, escopo e integridade. A entrega ocorre sem aprovação humana por mensagem; não criar gate `NEEDS_APPROVAL` para cada resposta comum.
- **ROTINA_AUTORIZADA (efeito TOOL):** mensagens ao próprio estudante pela Zapia e lembretes na agenda, quando integrações oficiais estiverem comprovadas, podem ser automáticos **dentro de consentimento prévio, destinatário/canal permitido, limites, minimização de dados, idempotência e readback**. A autorização é de escopo/rotina, não por mensagem. Sem conector autorizado ou credencial isolada, registrar `NOT_IMPLEMENTED`; não alegar envio.
- **SENSIVEL (efeito TOOL):** alterar políticas/credenciais, publicar a terceiros, expor dados pessoais ou integrar à `main` requer gate específico e autorização humana expressa quando prevista. Uma aprovação da atividade de estudo não concede poderes de administração.
- **Privacidade invariável:** este repositório é público; persistência de resultados pessoais permanece bloqueada até uma solução privada e verificável. O histórico não pode ser preenchido com dados inventados.
- **Controle proporcional:** aplicar GP-0/GP-1/GP-2/GP-3/GP-4/GP-5 às evidências e entregas pertinentes, sem converter testes de infraestrutura ou documentação em aprovação operacional do Tutor/Coach. Falha em ação sensível não bloqueia automaticamente orientação pedagógica independente daquela ação.

**Estado:** contrato documental para reconciliar PRs #9/#11/#5; não constitui integração real com Zapia, não reclassifica aprovações anteriores e não autoriza merge/deploy. A solução de duas GitHub Apps do PR #10 permanece proposta separada, não pré-requisito para toda orientação cognitiva.

## Governança e leitura obrigatória

0. **`PRODUCT.md`** é leitura obrigatória no START de engenharia (3º arquivo) e define o produto e a ordem de construção; não contém estado. Em conflito: `AGENTS.md` > `PRODUCT.md` > `ROADMAP.md`.
1. **Antes de qualquer trabalho operacional**, todo agente participante (Tutor, Coach, engenheiro documental, pedagógico, auditor ou integrador) deve recuperar e interpretar `AGENTS.md` e **`ROADMAP.md`** do HEAD atual, nessa ordem, e consultar os outros dois obrigatórios (handoff e CURRENT) em `settings.json`; demais fontes sob demanda.
2. Em checkout local, executar `python scripts/bootstrap.py` e `python scripts/roadmap_gate.py --check` no START; verificar hash SHA-256 e identificar o item RM e eventuais bloqueadores. Sem checkout, ler os arquivos via GitHub autenticado e registrar HEAD e SHA de cada fonte. Se faltar leitura, integridade ou contexto, **não executar decisões nem mutações**.
3. Na entrega, atualizar este roadmap se houver alteração relevante de estado, dependência ou prioridade; registrar evidência do commit no `memory/HANDOFF.md`. Nenhum status será promovido apenas porque um documento ou teste de infraestrutura existe.
4. **Proteção administrativa aplicada:** o proprietário informou execução com `--check` retornando OK via Termux. Consulta GitHub autenticada verificou `main.protected=true` e status obrigatório `validate` aplicável a todos em 04/11/2026. O endpoint detalhado de proteção retornou 403 à integração, portanto estes detalhes adicionais dependem do check administrativo do proprietário. `scripts/protect_main.py` deve ser usado para **verificar**; não reaplicar PUT sem motivo e revisão. `.github/copilot-instructions.md` amplia instruções ao Copilot consultivo, sem constituir gate nativo universal. `.github/copilot-instructions.md` amplia as instruções para o Copilot consultivo, sem criar uma barreira universal.
5. **Limite verificável:** o bootstrap lê bytes, confere UTF-8, presença, ordem, fila RM e integridade local; isso não prova compreensão semântica por LLM. A proteção da `main` impõe check de CI na integração, **mas não impede agentes externos de ignorarem bootstrap ou alterarem código e workflow no mesmo PR**. Um verificador de fonte confiável e gates nos orquestradores de Tutor/Coach permanecem pendentes.
6. Não publicar resultados pessoais enquanto o repositório for público nem habilitar flag por simples alteração. Nenhum merge/deploy sem autorização humana. O PR #3 de ponte Oracle/Telegram está encerrado fora de escopo, sem autorização para retomada.

## Estado observado

O estado vigente (`main`, último merge, frente ativa, PR e próxima tarefa) consta **somente** no bloco *Checkpoint vigente* e em `state/WORKFLOW.json`; esta seção não o duplica. Fatos estáveis:

- A obrigação de leitura permanece: AGENTS.md, ROADMAP.md, memory/HANDOFF.md e state/CURRENT.json; em engenharia, state/WORKFLOW.json também. Bootstrap verifica bytes e hashes, não compreensão semântica universal.
- `scripts/governance_sync_gate.py` verifica tarefa/PR/branch ativos, próxima tarefa e recibo SHA do último merge nos três documentos de checkpoint, e rejeita marcador de próxima tarefa divergente em qualquer ponto deles.
- RM-08 formal permanece `bloqueado`; GP-4 real não homologado. GP-3 integral, GQ-D e GP-5 também não homologados.
- `state/CURRENT.json`: E0, zero eventos e zero resultados; `state/PROGRESS.csv` intocado.
- Sem dados pessoais, credenciais, persistência, replay real, rede ou integrações externas.
- A CI remota não substitui bootstrap e hooks locais. A validação deve ser feita no SHA exato do PR, em push e pull_request; não herdar CI anterior.

## SIM-05 — reconciliação do broker (PR #22)

O broker atual `scripts/agent_entrypoint.py` já foi integrado e testado na `main`. A versão atual oferece `ReadOnlyAgentBroker`, perfis `tutor/coach` com START de quatro documentos e `engineer/auditor` com cinco, SHA externo confiável, checkout limpo, verificação de hashes, contexto documental e bloqueio de ações externas. As branches #11/#15 contêm versão anterior com lista de dez documentos, regras RM rígidas e API `AgentBroker` incompatível; sua composição exige métodos antigos que não existem na versão atual. As branches #12/#14 incluem snapshots de estado e documentos de governança desatualizados. Não copiar esses arquivos sobre a `main`. Os testes atuais de `tests/test_agent_entrypoint.py` já cobrem os invariantes ativos. Decisão de SIM-05: documentar a comparação, corrigir estado/handoff e manter branches originais preservadas; importar somente teste/código que demonstre lacuna funcional atual.

## SIM-06 — especificação Cognitive Gates v0.3-r2 (PR #23)

Recuperação estritamente documental da versão v0.3-r2 aprovada para especificação: PLAN, 27 CHECKS, recibo e verificador de proveniência. O aceite registrado limita-se ao plano e à derivação dos checks. O recibo registra 0/27 provas funcionais E2E, GQ-D REPROVADA, GQ-C NOT_RUN e GQ-O BLOCKED. A validação dos bytes não prova execução do Tutor/Coach. Não importar a proposta r3, não ativar gates de aprovação por mensagem e não habilitar ferramentas, credenciais ou persistência pessoal. Ver `docs/governanca/SPEC_COGNITIVE_GATES_R2.md`.

## Registro histórico — proposta Trusted Governance (PR #24; rótulo antigo SIM-07)

A branch histórica #10 propõe GitHub App externa, host Oracle, token efêmero e chaves Ed25519/RSA. A própria ADR da proposta reconhece que check verde pode persistir por até sete dias e que a janela de 10 minutos do publisher não é lease imposta pelo GitHub; logo, não garante revogação imediata em indisponibilidade. Não há App/Oracle instalados nem E2E real. Para o harness pessoal, manter `main` protegida, CI `validate`, PR serial e revisão; não integrar runtime, workflows ou segredos sem necessidade demonstrada e prova E2E de indisponibilidade/revogação. Ver `docs/governanca/DECISAO_TRUSTED_GOVERNANCE.md`.

## Registro histórico — ponte Oracle/Telegram/Calendar (PR #27; rótulo antigo SIM-08)

A branch histórica #3 contém MVP Telegram+Google Calendar com SQLite, Docker, adaptador LLM opt-in e testes offline, mas não há bots provisionados, OAuth real, Oracle implantada, conexão com Tutor/Coach ou auditoria independente. RATE-01, OPS-01 e PED-01 permanecem pendentes; a própria candidata documenta limites de retenção, backup e entrega exactly-once. Como a ponte introduz serviço 24/7, credenciais e uma interface ainda não decidida, não importar o código/workflow neste ciclo. Preservar branch original e considerar retomada em gates independentes após decisão explícita de interface/necessidade. Ver `docs/governanca/DECISAO_ORACLE_TELEGRAM_CALENDAR.md`.

## Registro histórico — inventário inicial de branches (PR #28; snapshot anterior)

O inventário autenticado lista 20 branches de trabalho além da `main`: oito refs de PRs integrados e 12 refs históricos fechados sem merge. As 12 refs têm decisão e SHA registrados em `state/WORKFLOW.json` e `docs/governanca/STATUS_BRANCHES_20261105.md`. Funcionalidades das cadeias API e FAPEC foram recuperadas seletivamente; branches antigas permanecem preservadas. Não apagar branches nesta etapa; qualquer limpeza exige inventário atualizado, backup e pedido separado.

## Fila de execução

Frente ativa e próxima tarefa: ver *Checkpoint vigente* e `state/WORKFLOW.json`. A entrega formal RM-08 permanece bloqueada pelos gates documentados. A preparação sintética foi integrada pelo PR #52 (RM-08-PREP) e a baseline formal pelo PR #55 (RM-08-BASELINE), sem homologar a linha formal RM-08; GP-4 real exige gates próprios.

Mapa do que impede cada frente pedagógica e do que é autônomo: `docs/pedagogia/MAPA_DESBLOQUEIO_FRENTES_20261107.md`.

**GP-3-MVP8 aceito pelo proprietário em 07/11/2026** como cobertura técnica mínima sintética (8 cenários, CI verde). Não promove GP-3 integral (permanece parcial: 46 sem teste canônico) nem GP-4, e não altera o status de RM-06.

**Estados permitidos:** `planejado`, `em_andamento`, `implementado_nao_homologado`, `bloqueado`, `homologado`. A classificação é rastreável por evidência do HEAD, não percentual arbitrário.

| ID | P | Frente / gate | Estado de partida | Definition of Done |
|---|---|---|---|---|
| RM-00 | P0 | Governança, ROADMAP, START/DELIVERY | implementado_nao_homologado | gates automáticos de entrega: proteção main confirmada; gate serial vincula PR à base main e ao SHA exato; CI verde no HEAD e pós-merge; hooks locais não foram executados via API |
| RM-01 | P0 | ENG-00 / GP-0: edital, recortes e retificações | implementado_nao_homologado | Fonte/versionamento verificados, alerta conhecido preservado, monitoramento efetivo |
| RM-02 | P0 | ENG-01/02 / GP-1: contratos, tentativas e ingestão | implementado_nao_homologado | IGP-12/13/14 integrados em schema aditivo; zero eventos pessoais a migrar; regressões legadas e testes negativos CI verdes; plataforma real não homologada |
| RM-03 | P1 | ENG-03 / GP-2: evidências E0–E4 | implementado_nao_homologado | E0-E4 integrados ao rebuild; desconhecidos explícitos; CI verde; sem evidência real para homologação pedagógica |
| RM-04 | P1 | ENG-04 / GP-2: fila adaptativa 523/324 | implementado_nao_homologado | Ranking por snapshot/política; desconhecidos explícitos; CI e contraprovas verdes; pesos provisórios sem calibração em dados reais |
| RM-05 | P1 | ENG-05 / GP-2: prescritor de cadernos | implementado_nao_homologado | Filtros em camadas e fallback; disponibilidade/IDs desconhecidos preservados; CI e contraprovas verdes; plataforma real não homologada |
| RM-06 | P1 | ENG-06 / GP-3: testes adversariais | implementado_nao_homologado | Matriz 102 IDs criada: 56 parciais, 46 sem teste canônico, 0 cenários end-to-end PASS; GP-3 permanece bloqueado |
| RM-07 | P1 | GQ-D/C/O do harness cognitivo | implementado_nao_homologado | 9 NCs: 1 OPEN, 6 PARTIAL_IN_MAIN, 2 PARTIAL candidate; 0/27 end-to-end PASS; GQ-D/C/O não homologados |
| RM-08 | P2 | ENG-07 / GP-4: ciclo Tutor–Coach | bloqueado | Recomendação → execução humana → resultado → reavaliação, persistência/replay consentidos |
| RM-08-PREP | P2 | ENG-07 / RM-08: preparação offline sintética (sem promover GP-4) | implementado_nao_homologado | Protótipo determinístico com fixtures sintéticas: recomendação, simulação sem plataforma, validação em memória, reconstrução e nova fila explícita; nenhuma persistência pessoal, replay real ou integração externa; RM-08 permanece bloqueado. |
| RM-08-BASELINE | P2 | ENG-07 / RM-08: baseline formal e avaliação de bloqueadores | implementado_nao_homologado | Baseline documentada no HEAD vigente; status e proveniência de GP-3, GQ-D, GQ-C e GQ-O reconciliados; critérios mínimos do ciclo e bloqueadores explícitos; sem persistência pessoal, integração externa ou promoção de GP-4. |
| RM-09 | P2 | Integrações gratuitas necessárias | planejado | Provas de autorização e fluxo com Gemini Notebook, Zapia e GitHub Projects; sem reabrir PR #3 |
| RM-10 | P2 | ENG-08 / GP-5: piloto | bloqueado | Privacidade, autorização, observações reais e avaliação prudente de utilidade |

**Plano de blocos da auditoria (01/12/2026, proposta a aprovar por ele):** a auditoria do repositório acrescentou os blocos B6 (higiene do START), B7 (edital canônico) e B8 (hooks de sessão) e os itens planejados AUD-01 a AUD-17, classificados por criticidade e importância em `docs/governanca/FILA_BLOCOS_CRITICIDADE_20261201.md` e em `state/BLOCOS.json`; a tabela acima **não mudou de status**.

**Frente B9 (02/12/2026, prioridade máxima por decisão dele; E118; proposta, nada aprovado):** fluxo de estudo (TEC) e revisão (Gemini Studio) com medição dos formatos e mensagens só no app, **reaproveitando** S1, S10, S14, S18 e o `delivery_gate` (a máxima de entrega por gate determinístico já é de 19/11/2026). Quatro blocos em cadeia em `state/BLOCOS.json`: `B9A`, `B9B`, `B9C`, `B9D`; cada um só começa com o anterior **validado** (`scripts/bloco_ordem_gate.py`). Vem depois do merge do #255. **Ligação à leitura (E118):** necessidades e achados têm ID (NEC-FLX, ACH-FLX) com destino em gate de B9A a B9D (`tests/test_cobertura_b9.py`); o construtor recebe a frente pela rota `engineering` (`bloco_ordem_gate`, E118, S14) e os agentes do run pela rota `study` (aviso de **proposta não vigente**, S10, S14, S18).

**Unificação em blocos (30/11/2026, decisão do proprietário):** as peças soltas da fila, do ROADMAP e do backlog foram agrupadas em 5 blocos validados inteiros em `state/BLOCOS.json` (Governança e Privacidade, Fonte e Edital, Qualidade Adversarial, Ponte, Ciclo Real; ordem 4, 3, 5, depois Ponte e Ciclo Real quando os atos dele chegarem). Os parágrafos RM-09 abaixo são **registro histórico datado**: frases como "nada foi executado/testado" e "RM-09 permanece `planejado`" descrevem o estado do PR citado, **não o estado atual**. O estado atual está em `state/BLOCOS.json`, `python scripts/next_task.py` (seção `blocos`), `docs/governanca/E82_HOOK_OBRIGATORIO_OBSERVADO.md`, `E83_CANAL_C5_C6.md`, `E84_HOOKS_DE_SESSAO_VALIDADOS.md` e no HANDOFF. A tabela acima **não mudou de status** (nenhuma frente foi homologada).

**RM-09 — subescopo offline:** contrato de comandos dos agentes à Zapia (PR-013: `config/agent_command_schema.json`, `scripts/agent_commands.py`) especificações S4 e S5 em `docs/especificacoes/` e perfil `agents/ZAPIA.md` validado por `scripts/agents_gate.py`. Não há prova de autorização, de fluxo com Gemini Notebook, Zapia ou GitHub Projects; **RM-09 permanece `planejado`** e nenhum teste usou conta real.

**RM-09 — L1 (S9):** `scripts/platform_read_guard.py` é a guarda **offline** da leitura direta das plataformas (lista fechada, somente leitura, taxa, bloqueio, saída mínima), testada com páginas sintéticas e mutações; **fecha por padrão e não lê conta alguma**. **RM-09 permanece `planejado`.**

**RM-09 — S15:** `docs/especificacoes/S15_ORQUESTRACAO_FLUXO_ROTINA_TEMPO.md` unifica o fluxo e a rotina dos agentes com a Zapia e o estudante e define, **como proposta**, a fonte de verdade do tempo (relógio injetado em UTC, fuso `America/Campo_Grande`, dia de estudo, idade máxima da projeção e quem acorda Tutor e Coach); **nada foi implantado, agendado ou testado**; rotina diária só com `AUTORIZO`, flags de escrita `false`, piloto depende de PJ e P9; **RM-09 permanece `planejado`**.

**RM-09 — S17:** `docs/especificacoes/S17_PESQUISA_AUTONOMIA_TUTOR_COACH.md` registra o requisito do proprietário de 21/11/2026 de dar pesquisa web (só leitura, com autonomia cognitiva) ao Tutor e ao Coach: perfil da banca, ciclo de aprendizagem e recuperação, simulação de prova, técnicas de indução de dúvida da banca e interpretação interdisciplinar, com fonte, data e confiança A/B/C e conteúdo web como dado. Em 21/11/2026 entrou o canônico `BASE_COGNITIVA_ESTRATEGICA_DO_COACH_DE_PROVA.md` (os outros cinco arquivos enviados já existiam, hash igual), com análise de cobertura e lacunas (S17-R12 a R18) e os perfis citando os canônicos como referência. **Texto dos perfis aplicado em `agents/TUTOR.md` e `agents/COACH.md` pela A1** (aprovado em 21/11/2026; o merge exige pedido expresso); não prova acesso à web nem eficácia; RM-09 permanece `planejado`.

**RM-09 — E3 (proposta):** `docs/governanca/E3_OPERACAO_PEDIR_RELATORIO_20261118.md` propõe, **só como texto para o proprietário aprovar**, a operação compartilhada `pedir_relatorio_desempenho` (Tutor e Coach, até 2 por dia: TEC e Gemini Notebook) e os eventos de início ("Iniciar estudos") e de encerramento ("finalizar estudos") na fila `entrada`, com a Zapia como interface única; a aplicação vem depois da persistência privada; **não altera** `agents/`, o esquema de comandos nem o gate, e depende de duas aprovações expressas (texto e merge); RM-09 permanece `planejado`.

**RM-09 — S16:** `docs/especificacoes/S16_ROTINA_ESTUDO_TOP10_UFMS_2027.md` traduz os requisitos do proprietário de 21/11/2026 (cargos 324 e 523, hierarquia do TEC, top 10 por matéria pelos percentuais do guia, entrega diária, comandos de início e encerramento, Notebook, lacunas) em requisitos S16-R1 a R16, separa intenção, especificado, implementado, testado e bloqueado, e registra as regras P1 a P8 (decididas pelo proprietário a partir das duas amostras de 21/11/2026, não versionadas) e o conflito C3 **para decisão do proprietário** (C1 e C2 também decididos). **Não lista o top 10, não cria comando e não implanta**; as tarefas T1 a T3 (`scripts/tec_no.py`, `scripts/top10_materia.py`, `scripts/entrega_diaria.py`) são código offline sintético, sem dado real; RM-09 permanece `planejado`.

**RM-00 — hook de perguntas só o que mudou (E13, PR #159):** altera `.claude/hooks/perguntas_boas_praticas.py` (contrato, aprovação expressa pendente); só lê o transcript; na dúvida pergunta como antes; **não observado em Claude Code real**. **[ATUALIZADO 30/11/2026, E84: o hook foi corrigido (`git -c`/`-C` contam como entrega; feedback de hook `isMeta` não reinicia o turno) e rodou no `claude` real 2.1.332: bloqueou e o harness respeitou o bloqueio (n = 1); a aprovação para tocar `.claude/hooks/` foi dada por ele em 30/11/2026. A frase acima é histórica.]**

**RM-00 — ativação do hook no projeto (E12-B, PR #158):** altera `.claude/settings.json` e `.claude/context-guard.json` (contrato, aprovação expressa pendente); preserva os hooks `Stop` existentes; **não testada a combinação dos três `Stop` em Claude Code real**. **[ATUALIZADO 30/11/2026, E82 e E84: os hooks do projeto carregaram em sessão real; o canal e a entrega final bloquearam juntos no mesmo `Stop` (29/11); perguntas e guard foram exercitados no `claude` real (E84). A combinação dos quatro de uma vez em processo novo NÃO foi exercitada. A frase acima é histórica.]**

**RM-00 — hook geral `HOOKG` (E12):** `scripts/claude_context_guard.py` e seu instalador são ferramenta de **usuário** (`~/.claude`) que mede o contexto e, aos 50%, obriga a preparar o prompt de start da próxima sessão (selo validado, bloqueio limitado do fim do turno, fallback gerado pelo script, entrega à sessão nova); registro em `docs/governanca/E12_HOOK_GERAL_PASSAGEM_ENTRE_SESSOES.md`; **não ativa nada no projeto** e **não foi testado em Claude Code real**; RM-00 permanece `implementado_nao_homologado`.

**RM-09 — lote C (roteiros do proprietário):** `docs/governanca/ROTEIRO_P9_RENOVAR_TOKENS_20261121.md`, `ROTEIRO_PJ_JANELA_PILOTO_20261121.md`, `ROTEIRO_CM_CONTROLE_DE_MUDANCA_20261121.md` e `ROTEIRO_RECONCILIACAO_523_20261121.md` descrevem os atos dele com comandos e frases literais, com teste de contrato; **nada foi executado**, nenhuma flag mudou e RM-09 permanece `planejado`.

**RM-09 — S10:** `docs/especificacoes/S10_NOTEBOOK_TUTOR.md` especifica o Notebook como ferramenta do Tutor (ponte pela Zapia, rascunho verificado por citação aberta, falha que fecha o efeito); **nada foi testado no Notebook** e **RM-09 permanece `planejado`**. **[SUPERADO 30/11/2026: o Notebook foi exercitado pela Zapia nas rodadas N1 (n1 a n1i; E43, E60, E65, E83A, E83), autorrelato B, n = 1 por prompt e sem homologação; "nada foi testado" é histórico.]**

**RM-09 — N2:** `scripts/notebook_prompt_validator.py` valida offline, **falhando fechado**, o prompt do Tutor ao Notebook (S10-R3; fecha o PR-002); **nada foi enviado ao Google nem à Zapia** e **RM-09 permanece `planejado`**.

**RM-09 — Z1:** `docs/governanca/PROMPT_TESTE_EXPORTACAO_TEC_ZAPIA_20261118.md` é o prompt, a encaminhar pelo proprietário, do teste de a Zapia trazer a exportação do TEC (um passo com efeito, só com a frase dele); **nada foi executado** e o conversor da L2 espera o relatório. **RM-09 permanece `planejado`.**

**RM-08-BASELINE — subescopo de avaliação formal:** reconcilia proveniência e situação atual de GP-3/GQ-D/GQ-C/GQ-O, documenta critérios de entrada e mantém RM-08 bloqueada enquanto faltarem provas. Não altera critérios aprovados, não implementa persistência, não habilita integrações e não homologa GP-4.

**RM-08 — reavaliação de 21/11/2026:** `docs/governanca/RM08_REAVALIACAO_20261121.md` reavalia os bloqueadores no HEAD vigente, lista os insumos que faltam do proprietário e **mantém RM-08 `bloqueado`**; não homologa GP-3, GQ-D, GQ-C, GQ-O nem GP-4.

**RM-08-PREP — subescopo autorizado após o PR #51:** especificação e protótipo offline sintético do fluxo recomendação → simulação de execução humana → resultado sintético → reavaliação. Este subescopo não altera a baseline formal de RM-08 (`bloqueado`), não constitui GP-4 homologado e não autoriza persistência pessoal, replay de dados reais, serviço ou integração externa. A promoção da linha formal de RM-08 exige baseline auditada própria e gates técnicos/independentes aplicáveis.

**Auditoria RM-01 (05/11/2026; atualizada em 07/11/2026):** workflow agendado e contrato read-only verificados. Em 05/11 nenhum run `event=schedule` existia; em 07/11 foram observados dois (`42279755785` e `42397876811`, ambos `success`, `no_change_observed_on_single_page`), o que verifica o **agendamento**. SHA dos bytes remotos FAPEC/UFMS permanece ausente, equivalência `unverified`, cobertura de uma página e `ALERTA-DOC-01` aberto. Ver `docs/governanca/RM01_AUDITORIA_FONTES_MONITORAMENTO_20261105.md`. RM-01 continua `implementado_nao_homologado` até evidência documental remota verificável.

**Dependências:** RM-00 e RM-01 podem avançar em paralelo; RM-02 → RM-03 → RM-04 → RM-05, com RM-06 testando cada incremento; RM-07 requer avaliação independente própria; RM-08/09 e RM-10 dependem de gates técnicos, segurança e autorização.

## Critérios de promoção

Para mudar status, registrar no mesmo fluxo de entrega: `roadmap_id`, base/HEAD SHA, escopo, diff, testes por cenário e commit, resultados da CI, readback, auditoria independente quando exigida, autorização humana quando aplicável, decisão e próximos bloqueadores. `SKIP`/`NOT_RUN` não é `PASS`. A validação de infraestrutura não comprova eficácia pedagógica; protótipos e POCs sintéticas não equivalem a dados reais.

**Contratos permanentes:** estudar pelo edital original enquanto se monitoram retificações verificadas; TEC/Qconcursos operados legitimamente pelo estudante, sem acesso privado presumido; adaptação flexível, sem cronogramas rígidos; preservar event logs, integridade documental e evidências de correção. Não duplicar entregas ou inventar desempenho.

## Checkpoint de tratamento de não conformidades — 04/11/2026

- Auditoria independente do PR #9: **G0 e GQ-H REPROVADOS**, 2 NCs P0 e 4 P1. CI verde não revoga esse parecer.
- **NC-PR9-01 (P0):** [PR #10](https://github.com/Andraus35/UFMS-MEU-ESTUDO/pull/10) propõe gate de governança da base protegida e assinatura Ed25519; **ainda não está na main nem é required check**. Necessita auditoria externa e evitar falsificação de check pelo mesmo aplicativo GitHub Actions.
- **NC-PR9-02 (P0):** [PR #11](https://github.com/Andraus35/UFMS-MEU-ESTUDO/pull/11) propõe admissão Tutor/Coach com START fail-closed; **sem serviço remoto, sem migração de credenciais e sem prova de cobertura universal**. As ações externas permanecem bloqueadas no protótipo.
- **NC-PR9-03 (P1):** esta candidata agora fixa linha de base de prioridade, estado e critério de conclusão de cada RM-00 a RM-10, com contraprovas de promoção, rebaixamento de prioridade e enfraquecimento de critério. A baseline é código do próprio PR e **não prova aprovação humana independente nem mérito semântico**. Alterações futuras exigem mudança auditada do contrato e evidência.
- **NC-PR9-04 (P1):** documento `docs/API_WRITE_GOVERNANCE.md` atualizado com estado vigente da branch e observações históricas; auditoria independente deve verificar ausência de contradições restantes.
- **NC-PR9-05 (P1):** adaptador `scripts/api_write_guard.py` permanece intencionalmente restrito ao PR #1 histórico, **não cobre o PR #9**; não remover guardrails para simular fechamento.
- **NC-PR9-06 (P1):** proteção `main.protected=true` e `validate` obrigatório são confirmados; auditor obteve 403 para a política administrativa detalhada. Confirmação completa ainda requer leitura independente com permissão adequada.
- **Gate de saída:** reauditoria G0/GQ-H do novo HEAD, testes de adversário contra fonte de check externa confiável, broker real com credenciais confinadas e aceite humano para qualquer merge.

## Repriorização proporcional dos bloqueadores (decisão do proprietário, 04/11/2026)

- O antigo gate P0 de duas Apps/atestado criptográfico do PR #10 é **opcional** para a governança de código de um harness pessoal; não é condição para orientar o estudante. Permanece documentado como alternativa de defesa aprofundada, sem homologação operacional e sem implantação.
- **RM-00** passa a requerer START/DELIVERY reproduzíveis, CI e proteção da `main` comprovadas, e gates automáticos de entrega. A eficácia funcional do Tutor/Coach depende de GP-0–GP-5 e não de Apps de administração do GitHub.
- O bloqueio de gravação pessoal em repositório público, a proibição de fingir integração com Zapia e a exigência de autorização humana para merge/alterações estruturais sensíveis permanecem. **Não** há aprovação humana exigida por mensagem de orientação ordinária.
- A reclassificação estratégica altera o contrato e sua baseline conjuntamente, com testes de regressão no mesmo commit; não promove RM-00 a `homologado` nem encerra NCs por mera declaração.

## Saneamento dos PRs e estado das dependências (04/11/2026)

- **PR #4:** encerrado sem merge por redundância verificável: seus 15 blobs coincidem exatamente com os 15 correspondentes do PR #5. O histórico permanece acessível.
- **PR #10:** encerrado sem merge como desenho de segurança avançada não implantado, inadequado como pré-requisito geral da cognição pessoal. Permanecem os riscos residuais de origem do check e privilégio administrativo; **não declarar homologação de #10**.
- **PR #9:** revisão do contrato de autonomia, RM-00 e contraprovas documentais. Head pré-checkpoint `215781e45ab3bedf458df8281fc9b83c8d60678c`, CI push [41937833645](https://github.com/Andraus35/UFMS-MEU-ESTUDO/actions/runs/41937833645) e PR [41937839676](https://github.com/Andraus35/UFMS-MEU-ESTUDO/actions/runs/41937839676), ambos `success`, **184 testes OK**. Não equivale a gate cognitivo funcional homologado.
- **PR #11:** permanece draft; a base agora é a branch do PR #9 para tornar explícita a dependência dos dez arquivos de START. Seu executor real, Zapia e gateway com credenciais isoladas continuam pendentes.
- **PR #5:** permanece draft; PLAN r2 aprovado apenas como especificação, proposta r3 não aprovada e 27 checks funcionais ainda `NOT_RUN`. A base antiga e a composição exigem revalidação antes de merge.
- **`main`:** inalterada. Não houve merge, implantação de App ou habilitação de gravação de dados pessoais. As alterações nesta documentação usam API GitHub, sem execução de hooks locais. O novo SHA de checkpoint e a sua CI exigem readback após publicação.

## Referências

- [AGENTS](AGENTS.md) · [Settings](settings.json) · [Handoff técnico](memory/HANDOFF.md) · [Handoff pedagógico](docs/pedagogia/HANDOFF.md)
- [Plano de implementação ENG-00–08](docs/pedagogia/PLANO_IMPLEMENTACAO_GATES_v1.8.md) · [102 critérios GP-0–GP-5](docs/pedagogia/RASTREABILIDADE_GATES_v1.8.md)
- [PR #5: Cognitive Gates](https://github.com/Andraus35/UFMS-MEU-ESTUDO/pull/5) · [Auditoria histórica](docs/auditorias/AUDITORIA_BRANCHES_E_MERGES_2026-11-04.md)


## Fila de simplificação pessoal — 05/11/2026

**Finalidade:** eliminar burocracia de engenharia comercial sem sacrificar privacidade, fonte do edital, rastreabilidade, idempotência ou recuperação entre sessões. **Este bloco é a fila prioritária e operacional de saneamento.** A fila RM-00–RM-10 acima continua como backlog funcional legado até sua reconciliação; em caso de conflito de **ordem de trabalho de saneamento**, prevalece esta fila SIM. Não interpretar documento aprovado ou CI verde como funcionalidade operacional homologada.

**Fila SIM concluída:** SIM-11 / PR #35 foi integrado em `d6390de09419dbf642e8487aeae167a607840f47`. SIM-12 ajusta o gate serial para aceitar IDs `RM-XX` e habilita a retomada da fila funcional após o encerramento da fila SIM. **Fila de simplificação concluída**; após merge de SIM-12, iniciar RM-00.

**Critério de criticidade:** **ALTA** = exposição de dados, corrupção/duplicação de estado, erro oficial relevante ou escrita com efeito irreversível; **MEDIA** = continuidade, conflitos de integração, manutenção e baixa observabilidade; **BAIXA** = excesso de arquivos, branches históricas e apresentação sem dano imediato. ALTA e MEDIA demandam contraprovas negativas e CI no HEAD antes de encerramento. BAIXA exige inventário/justificativa e pode ser documentada sem bloquear uso cotidiano.

| ID | Criticidade | Problema e resultado exigido | Como executar e decisão de saída | Contraprovas exigidas / fonte de testes | Estado |
|---|---|---|---|---|---|
| SIM-01 | ALTA | Estado de visibilidade contraditório em documentos; nenhum resultado individual pode vazar | Conferir `get_repo.visibility`, reconciliar ADR-004 e documentos; testar rejeição da flag de dados; aceitar apenas leitura autenticada atual | `tests/test_write_policy.py`, `tests/test_ci_gate_contract.py`; teste: habilitação indevida deve falhar | concluido |
| SIM-02 | ALTA | Escrita por API pode burlar hooks ou perder confirmação; preservar histórico sem duplicar | Auditar cadeia PR #13→#17→#18 no HEAD real; contraprovar ACK perdido, CAS, readback de blob e cliente com token direto; consolidar só o essencial, sem alegar enforcement universal | `tests/test_api_write_guard.py`, `tests/test_ci_gate_contract.py`; ampliar E2E negativo antes da integração | concluido |
| SIM-03 | ALTA | O monitor FAPEC está integrado, mas faltava prova CLI ponta a ponta dos estados e metadados; o cron real continua não comprovado | Preservar PDF original e alerta p. 13; testar via subprocess os estados 0/2/3 e os metadados read-only com fixtures offline; nenhuma retificação automática | `tests/test_fontes_oficiais.py`, `tests/test_edital.py`, `tests/test_monitor_fapec.py`, `tests/test_monitor_fapec_schedule.py`, `tests/test_monitor_fapec_cli.py`; teste: publicação candidata/inconclusiva nunca pode ser tratada como estabilidade | concluido |
| SIM-04 | MEDIA | Dez PRs draft/abertos e 22 branches criam frentes concorrentes e risco de merge indevido | Mapear árvore de dependências; manter #9 como fila, avaliar #9→#14→#15 e #13→#17→#18; consolidar uma entrega por capacidade, encerrar duplicados só após equivalência de blobs e testes, sem apagar branches com código exclusivo | `tests/test_ci_gate_contract.py`, `tests/test_agent_gates.py`; exigir diferença final e CI do HEAD | concluido |
| SIM-05 | MEDIA | Bootstrap de dez arquivos, inclusive edital integral, custa contexto e contradiz recuperação seletiva | Reduzir leitura por sessão a AGENTS, ROADMAP, HANDOFF e CURRENT; demais normas e chunks sob demanda; reconciliar `settings.json`, `agent_gates.py`, docs, testes e branches empilhadas no mesmo commit testado | `tests/test_agent_gates.py`, `tests/test_roadmap_gate.py`; mutantes: ordem errada, arquivo essencial ausente, edital carregado sempre | concluido |
| SIM-06 | MEDIA | Handoff extenso e antigos checkpoints confundem estado atual com histórico | Manter resumo vigente no topo e histórico imutável abaixo; cada entrega aponta SHA, CI, item SIM/RM, bloqueador e próximo comando; testar retomada usando só arquivos mínimos | `tests/test_agent_gates.py`, `tests/test_roadmap_gate.py`; teste: falta de próxima tarefa deve falhar | concluido |
| SIM-07 | MEDIA | Gate de orientação cognitiva misturado a operações externas bloqueia Tutor/Coach sem necessidade | Separar orientação automática de ferramentas com efeito; gatilhar consentimento por escopo para lembretes/Zapia, não por mensagem; negar envio inexistente/credencial exposta | `tests/test_write_policy.py`, `tests/test_agent_gates.py`; negativo: ferramenta não instalada não pode alegar envio | concluido |
| SIM-08 | MEDIA | Sobrecarga de gates, avaliações repetidas e docs redundantes atrasa estudo e CI | Executar suíte focada para mudança, depois CI central completa; conservar testes de privacidade, integridade do edital, estado e hooks; remover gates duplicados só com comparação antes/depois | `tests/test_ci_gate_contract.py`, `tests/test_harness.py`; teste: remoção de gate essencial deve falhar | concluido |
| SIM-09 | BAIXA | Branches antigas de PRs mesclados/fechados poluem visão, mas histórico é recuperável | Listar candidatas pós-merge e POCs; confirmar HEAD contido em `main` ou preservação no PR antes de pedir exclusão; não deletar nesta entrega | registro: `docs/auditorias/AUDITORIA_BRANCHES_E_MERGES_2026-11-04.md`; risco aceito até limpeza confirmada | concluido |
| SIM-10 | BAIXA | Múltiplos relatórios e especificações históricas não precisam ser lidos em toda sessão | Arquivar/rotular material consultivo antigo, preservar links e decisões; não eliminar conhecimento ou provas únicas | registro: `docs/pedagogia/README.md`; consultar sob demanda, sem bloquear Tutor/Coach | concluido |
| SIM-11 | MEDIA | Estado pós-merge e inventários operacionais ficaram desatualizados após PR #34, criando divergência entre fonte remota e documentos de retomada | Conferir os 27 refs de trabalho contra main, atualizar contagens e SHA pós-#34, reconciliar WORKFLOW/ROADMAP/HANDOFF/AGENTS e preservar históricos | `tests/test_sim09_branch_inventory.py`, `tests/test_single_flow_gate.py`, `tests/test_agent_gates.py`; negativo: contagem, SHA, PR ativo ou marcador terminal divergente deve falhar | concluido |
| SIM-12 | MEDIA | O gate serial aceitava somente IDs SIM e impedia a transição após concluir a fila de saneamento para os itens RM do backlog funcional | Aceitar IDs SIM/RM, validar tarefa ativa e próxima tarefa no ROADMAP e manter a fila SIM terminal sem bloquear a fila RM | `tests/test_single_flow_gate.py`, `tests/test_agent_gates.py`; negativo: tarefa fora da fila, próxima tarefa divergente ou terminal sem marcador deve falhar | concluido |

### Procedimento obrigatório de retomada e entrega da fila SIM

1. **START:** identificar repositório, branch e HEAD; ler `AGENTS.md`, esta seção do `ROADMAP.md`, `memory/HANDOFF.md` e `state/CURRENT.json`. Conferir o próximo ID e dependências, **não** assumir resultados de sessões anteriores. Os demais arquivos são consultados sob demanda. A candidata SIM-05 reduz o START a quatro arquivos; CI e readback devem confirmar a implementação antes de integração à main.
2. **EXECUÇÃO:** apenas uma ação SIM de cada vez. Para ALTA/MEDIA, reproduzir contraprova negativa, corrigir, rodar testes de regressão e CI do HEAD final. Se a contraprova ainda não existe, o item continua aberto; referência a arquivo de testes não comprova execução ou cobertura.
3. **DELIVERY:** registrar no roadmap e handoff: ID, achado, antes/depois, testes realmente executados e falhas, SHA/CI e próxima ação; avançar status só com evidência. BAIXA pode permanecer `documentado`, com motivo de aceitação.
4. **Higiene:** somente fechar PR comprovadamente substituído; manter histórico no GitHub. Excluir branch somente depois de inspecionar dependentes e confirmar preservação, sem force-push nem reescrita de histórico.
5. **Antirregressão:** alteração desta fila exige atualizar seus testes de contrato no mesmo commit. O validador acusa ausência/reordenação/desclassificação ou perda de plano de teste em ALTA/MEDIA, mas não substitui auditoria funcional nem proteção administrativa.

**FOTOGRAFIA HISTÓRICA ANTERIOR AO SANEAMENTO — não usar para decidir:** `main` = `676dd5d3259c66ba97c3e7e3338451cfc4e5cd68`, protegida com check `validate`; repositório público; 22 branches, 10 PRs abertos (#5, #9, #11–#18) e 8 encerrados. São números de inventário, sujeitos a nova conferência; não usar como condição de teste permanente.


### HISTÓRICO — checkpoint SIM-05 de START leve (05/11/2026)

A candidata do PR #9 muda a carga de sessão de dez para **quatro arquivos** (`AGENTS.md`, `ROADMAP.md`, `memory/HANDOFF.md`, `state/CURRENT.json`). O edital integral segue imutável, acessível por índice/chunks sob demanda. Os 45 KB de checkpoints antigos ficam preservados em `memory/HANDOFF_ARCHIVE_2026-11-05.md`; somente o handoff vigente é lido em todo START. Exigir CI do HEAD completo, contraprovas negativas, readback remoto e reconciliação de PRs empilhados antes de declarar SIM-05 concluído. Não declarar que a mudança já chegou à `main`.


### HISTÓRICO / FOTOGRAFIA SUPERADA — inventário de branches/PRs (05/11/2026, antes do encerramento)

**FOTOGRAFIA SUPERADA, não vigente:** 22 branches; 10 PRs abertos, todos em draft; 8 PRs encerrados. Partição dos refs: 1 `main` protegida + 10 branches HEAD de PRs abertos + 5 branches de PRs já mesclados (#1, #2, #6, #7, #8) + 3 branches de PRs encerrados sem merge (#3, #4, #10) + 3 branches POC Zapia sem PR ativo. Não apagar pelo nome; confirmar HEAD, ancestralidade, dependentes e salvamento do trabalho.

**Mapa das dez propostas:**

| Cadeia ou frente | PRs abertos | Diretriz de consolidação sem perda |
|---|---|---|
| START/roadmap + saneamento documental + broker | #9 → #14 → #15; #11, #12 paralelos | Manter #9 como ponto de reforma; #14 reaplica a capacidade de #12; #15 propõe composição do broker de #11. **Os blobs dos scripts #11/#15 e #12/#14 não são idênticos**, então não fechar por suposição: comparar funcionalidade, arquivos e testes, e recongelar no novo HEAD de #9 antes de substituir os PRs isolados |
| Segurança de escrita API | #13 → #17 → #18 | Considerar somente a cadeia com correções acumuladas; testar casos negativos reais e reconciliação do HEAD; consolidar numa proposta integrada após homologação, sem merge automático de ancestrais redundantes |
| Motor cognitivo | #5 | Retomar quando os testes funcionais previstos estiverem implementados, sem usar documentação como prova de operação |
| Monitor FAPEC | #16 | Frente separada de monitoramento, sem efeitos externos indevidos; auditar idempotência, fonte e permissões antes da integração |

**Higiene segura:** primeiro obter CI e readback na candidata consolidada, depois comprovar com comparação de árvores/blobs e testes quais PRs podem ser fechados como substituídos; fechar PR não exclui branch, e exclusão só após comprovação de não dependência e preservação. As três POCs históricas e as branches de PRs mesclados são candidatas à limpeza posterior (SIM-09 BAIXA), não prioridade sobre privacidade e segurança de escrita. **Nenhum PR foi fechado ou branch removida por esta auditoria.**

**Alerta de integração:** modificar #9 altera a base lógica de #14/#15; a CI de cada HEAD antigo não valida automaticamente a composição contra o novo HEAD. Retarget/rebase e novos testes no commit efetivo são necessários. A `main` não é alterada por este inventário.


## Política permanente: uma tarefa → uma branch → um PR → um merge

**Decisão do proprietário em 05/11/2026:** é proibido desenvolver frentes em paralelo. **A única fonte do estado operacional é `state/WORKFLOW.json`**; o ROADMAP define a fila e criticidade, o HANDOFF orienta a retomada e `state/CURRENT.json` é exclusivamente a projeção de desempenho de estudos. Divergências devem bloquear a ação de engenharia até reconciliação.

**Transição excepcional:** o PR #9 é a única frente ativa, tarefa **SIM-04** (encerrar dispersão e fixar o contrato). **SIM-01** é a próxima tarefa *somente após o merge do #9*. O PR #9 possui trabalho de fases anteriores; esta exceção não autoriza novos desenvolvimentos de outros itens nesta mesma branch. Todos os demais PRs abertos em 05/11/2026 (#5, #11, #12, #13, #14, #15, #16, #17 e #18) devem ser encerrados **sem merge e com HEAD registrado** no estado para posterior recuperação sequencial. Branch histórica fechada não é branch de trabalho ativa. Não apagar ref histórico durante a transição.

**Protocolo determinístico entre sessões:**

1. **START:** ler `AGENTS.md`, `ROADMAP.md`, `memory/HANDOFF.md`, `state/CURRENT.json` e, para engenharia, `state/WORKFLOW.json` do mesmo HEAD. Executar `python scripts/single_flow_gate.py --check`; em CI há também `--remote` com listagem do GitHub. Se houver mais de um PR aberto ou PR diferente do estado, **parar e sanear**, nunca iniciar outra tarefa.
2. **TRABALHO ÚNICO:** atuar **somente** no item `active.task_id`; usar **uma única branch de trabalho e um PR draft** para todos os commits de correção e testes desse item. Não criar PR de teste, PR corretivo, PR de auditoria ou branch empilhada; revisões e contraprovas são commits na mesma branch.
3. **TESTES E GATES:** para ALTA/MEDIA, contraprovas negativas do risco, suíte focada, CI completa e readback do HEAD remoto; BAIXA pode ser documentada, sem bloqueio desnecessário. `SKIP` não é sucesso. Conclusões de CI não substituem auditoria funcional nem confirmação de privacidade.
4. **FIM DA TAREFA:** atualizar estado, ROADMAP e handoff na mesma branch. Somente após revisão/autorizações aplicáveis, checks válidos e decisão de integração, mesclar o PR na `main`. **Não iniciar a próxima tarefa enquanto a anterior não estiver efetivamente mesclada e seu estado reconciliado.**
5. **PRÓXIMO CICLO:** abrir então a próxima única branch diretamente da `main`, criar **um único PR draft** e atualizar `active` no estado. Recuperar apenas os arquivos de PRs encerrados que forem necessários, por SHA/PR histórico; nunca reabrir várias frentes.
6. **LIMPEZA:** branches históricas podem permanecer arquivadas sem PR aberto. Excluir uma branch só após conferir dependências, refs e preservação de código; não praticar `force-push`.

**Enforcement:** `scripts/single_flow_gate.py --check` valida o contrato e a coerência local; `--remote` compara a lista atual de PRs do GitHub com o único PR do estado e reprova workflow de branch concorrente. A CI observa **depois** do push: ela **não impede fisicamente** alguém com token de criar branch ou PR. Para proteção universal, manter `main` protegida e limitar credenciais e permissões; nunca confundir gate do PR com controle administrativo do GitHub.

### Ensaio adversarial do START — 05/11/2026 (SIM-04, apenas continuidade desta frente)

**Candidata ensaiada:** `8170e3771f8b29cfab51f9b4d95b3334e8cac717`. CI de push [42037230359](https://github.com/Andraus35/UFMS-MEU-ESTUDO/actions/runs/42037230359) e de PR [42037236502](https://github.com/Andraus35/UFMS-MEU-ESTUDO/actions/runs/42037236502) **success**, 215 testes. Contraprovas novas em `tests/test_start_effectiveness.py` (10) e contraprova de remoção da etapa em `tests/test_ci_gate_contract.py`. Histórico de CI é prova do checkout ensaiado; **este registro documental produzirá um SHA posterior que precisa de CI própria**.

- **Aprovado, com limite explícito:** o START comum lê quatro arquivos de bootstrap com recibo SHA-256; o novo comando `python scripts/bootstrap.py --mode engineering` exige quinto arquivo (`state/WORKFLOW.json`), valida tarefa/PR/branch e emite hashes de todos os cinco. A CI executa o START de engenharia mais a checagem remota do PR. `--mode study` continua independente do estado da engenharia.
- **Contraprovas negativas passando:** falta/corrupção de `WORKFLOW.json`, tarefa ausente da fila, arquivo obrigatório vazio, ordem incorreta e modo desconhecido resultam em falha; remoção do comando de CI também é detectada.
- **ALTA — risco remanescente:** não há prova nem controle nativo universal que obrigue qualquer sessão externa do ChatGPT, Zapia, Tutor ou Coach a chamar o START antes de responder ou escrever. Scripts/hashes provam leitura dos bytes por programa controlado, **não leitura/interpretação semântica por modelo**. Para eliminar o risco operacional, integrar futura execução real a um ponto de entrada que rejeite operações sem recibo válido; testar E2E com bypass deliberado.
- **MEDIA — risco remanescente:** hashes locais não vinculam automaticamente os arquivos ao mesmo HEAD **remoto** em clientes que buscam documentos isoladamente por API. Confirmar ref único e SHAs pelo conector em cada sessão de API. O Roadmap ainda contém fotografias históricas de PRs anteriores; a fonte vigente de trabalho é `state/WORKFLOW.json`, não os parágrafos históricos.
- **BAIXA — não bloqueante:** Roadmap longo; recuperar seção operacional e documentos adicionais sob demanda. Não eliminar histórico enquanto for fonte única de decisões.

**Decisão de fluxo:** não abrir branch nem PR novos; o PR #9 permanece tarefa SIM-04 até homologação e merge. Somente depois iniciar SIM-01. O fato de a suíte passar não significa homologação universal do START.

### Checkpoint de contraprova do broker (05/11/2026) — mesma frente SIM-04

O PR #9 incorpora um **broker local mínimo, somente leitura** em `scripts/agent_entrypoint.py`, adaptado seletivamente das propostas históricas #11/#15. Diferentemente do broker legado, usa o bootstrap vigente de **quatro arquivos para tutor/coach e cinco para engenharia/auditoria**, sem exigir a transcrição integral do edital. O broker não contém ações com efeito externo; seu método de contexto fornece textos e hashes a um futuro orquestrador de IA.

- **Candidata testada:** `7561cba812a4d5545635931594ddae2a99262c45`. CI push [42038174394](https://github.com/Andraus35/UFMS-MEU-ESTUDO/actions/runs/42038174394) e PR [42038187668](https://github.com/Andraus35/UFMS-MEU-ESTUDO/actions/runs/42038187668) **success**; **228 testes** com 12 novos casos de broker + contrato de presença na CI.
- **Negativos verificados:** sem SHA confiável, SHA Git divergente, checkout sujo, arquivo obrigatório ausente/corrompido, recibo reutilizado após alteração de bytes, symlink, papel desconhecido e ação de escrita/integração externa → **rejeição**. `model_context()` disponibiliza os textos do START validado e seus digests, mas não comprova que um LLM os compreendeu.
- **Pendência material de ALTA:** este código não é o executor implantado de Tutor/Coach, nem guarda credenciais de serviços. A eficácia universal da leitura somente poderá ser demonstrada quando um orquestrador real passar obrigatoriamente pelo broker, com contraprovas de bypass e bloqueio de tokens diretos; **não promover tal status por CI local**.
- **Transição preservada:** manter SIM-04 e PR #9 como única frente, sem abrir outro PR para retomar legado. Próxima tarefa SIM-01 somente após revisão e merge do #9. Este parágrafo produz nova revisão e requer CI própria.

### Saneamento determinístico da transição pós-merge — SIM-04 (05/11/2026)

**Não confundir fechamento com integração.** A candidata do PR #9 torna a resolução remota do ciclo explícita:

- **`active_pr`:** exatamente um PR aberto, cujo número e branch coincidem com `state/WORKFLOW.json`; só há trabalho nessa branch.
- **`awaiting_next_task`:** nenhum PR aberto, evento `push` na `main`, e consulta autenticada ao PR anterior comprova `state=closed`, `merged_at` preenchido, head/base corretos e checkpoint `phase=review` ou `merge_ready`. Neste estado, `active` é referência histórica do ciclo mesclado, e a próxima tarefa vem de `next_task_after_merge`.
- **`blocked`:** PR encerrado sem merge; PR concorrente; consulta GitHub indisponível; SHA/contexto divergente; tentativa de trabalhar em outra branch; evento desconhecido. Nenhum desses casos permite iniciar tarefa nova.
- A mensagem do `bootstrap.py` não confunde mais o ciclo local com estado remoto; a sincronização da próxima tarefa com o roadmap é obrigatória e testada.
- O handoff foi reduzido a instruções vigentes; inventários de dez PRs e cadeias antigas no histórico acima **não têm efeito de autorização**. Trabalhos exclusivos nos PRs encerrados permanecem guardados pelos SHAs.

**Critério desta entrega:** contraprovas de PR fechado sem merge, merge verdadeiro, base divergente, PR concorrente, ausência de leitura confiável, fase anterior não revisada, e compatibilidade dos testes com ciclos futuros; CI no HEAD final e readback do PR. Nenhum merge ou exclusão de branch realizado por esta correção.

### Integração legada — primeira frente SIM-01 (05/11/2026)

Após o merge comprovado do PR #9, a recuperação das 13 branches preservadas foi classificada em `docs/governanca/PLANO_RECUPERACAO_BRANCHES_20261105.md`. Uma delas já é ancestral da `main`; as 12 restantes não devem ser mescladas em bloco, pois contêm sobreposições, regras antigas e integrações sem implantação. SIM-01/PR #19 é a **única frente**; mantém a escrita de resultados pessoais proibida no repositório público, acrescenta contraprovas de vazamento do estado projetado, reconcilia ADR/handoff e encaminha API → SIM-02, FAPEC → SIM-03, broker/infra → fases posteriores. Nenhum código de cliente externo nem credencial é habilitado por esta documentação.

### SIM-02 — candidato API recuperado da cadeia #13→#17→#18 (05/11/2026)

O PR #20 é a única frente ativa; seu código deriva seletivamente da branch histórica `fix/api-postcommit-content-bound-20261105` (SHA `daec1f626c0bf43a22a565eaac3a290bc71f83c5`). Integra no PR os controles de `scripts/api_write_guard.py`, a transação `scripts/api_write_transaction.py` e seus testes, sem mesclar branches intermediárias nem substituir o bloqueio de privacidade do PR #19. O escritor permanece **opt-in** via `UFMS_ENABLE_GITHUB_WRITE=1`, requer `GH_TOKEN` no host confiável e não deve ser acionado por LLM ou por sessão sem credenciais controladas. O readback autenticado confere os bytes finais por Git blob SHA, CAS/fast-forward e dados de PR no GitHub; teste de CI sozinho não prova controle de clientes externos. A liberação operacional de escrita externa requer implantação e teste E2E próprios. **Nenhum efeito externo habilitado pela integração do código.**

### SIM-03 — monitor FAPEC read-only e prova CLI (PR #21 + PR #29)

O PR #21 já integrou `.github/workflows/monitor-fapec.yml`, `scripts/monitor_fapec.py` e `tests/test_monitor_fapec_schedule.py` à `main`. O workflow tem `schedule` diário (`17 12 * * *` UTC) e `workflow_dispatch`, usa `contents: read`, checkout com `persist-credentials: false`, sem secrets e sem execução em push/PR. O monitor consulta uma única página FAPEC; não verifica exaustivamente boletim UFMS/DOU, não baixa nem aplica retificações e não resolve o alerta cronológico do Anexo II, p. 13. O PR #29 acrescenta teste CLI ponta a ponta com fixtures offline para confirmar os códigos 0 (estabilidade observada somente na página), 2 (revisão humana) e 3 (inconclusivo), além dos metadados `writes=false` e `normative_revision_verified=false`. **A configuração do cron e o teste estático não provam execução; o agendamento foi verificado em 07/11/2026 por dois runs `event=schedule` bem-sucedidos (`42279755785`, `42397876811`), o que não prova ausência de retificações.** O alerta p. 13 e o PDF original permanecem inalterados.


## Fechamento pós-merge e saneamento de branches — 06/11/2026

- PR #50 integrado na `main` em `4ca27e8db66073ce8ad57b812070094d6c4dca1e`; CI pós-merge run `42158000977` concluiu `success`.
- Execução local autenticada pelo proprietário via Termux: 29/29 branches candidatas revalidadas individualmente imediatamente antes da exclusão; 29 exclusões confirmadas; 0 impedimentos.
- Preservação final reportada pelo script: 13/13 branches históricas, 42/42 refs de backup e `main` no SHA acima.
- **Limite da evidência:** os totais de exclusão e preservação foram lidos da saída final do script Termux fornecida pelo proprietário; a consulta GitHub confirmou o estado remoto listado, o PR fechado/mesclado e a CI. Não se declara execução dos hooks locais nesta sessão.
- Próxima tarefa então indicada (06/11/2026): RM-08. Seu status e baseline formais permanecem `bloqueado`; este registro não constitui autorização para iniciar implementação, mudar baseline, homologar GP-3/GQ-D/GP-4 ou liberar dados pessoais/integrações reais.
