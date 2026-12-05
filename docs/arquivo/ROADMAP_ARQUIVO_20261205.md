# Arquivo de `ROADMAP.md`, registros históricos e checkpoints superados

**Texto movido sem alteração pelo lote AUD-02 (05/12/2026), a partir da linha original em `ROADMAP.md` antes do lote. Histórico, não estado vigente; o estado está em `state/WORKFLOW.json`.**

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


