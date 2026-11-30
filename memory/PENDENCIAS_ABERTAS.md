# Pendências abertas, limites e saneamento entre sessões (registro de passagem; atualizado em 30/11/2026, PR #240)

**Para que serve:** o hook de contexto (`scripts/claude_context_guard.py`) sela um prompt de start que mora **só no container** (`~/.claude/handoffs/`, some se ele for reclamado). Este arquivo é a cópia **versionada** de tudo o que a sessão cedente deixou sem resolver: **nada que está aqui pode ser descartado sem ser resolvido ou decidido pelo proprietário**. A fila viva continua em `state/WORKFLOW.json` e o plano em `state/BLOCOS.json`; este arquivo **não repete** os itens da fila (ver `python scripts/next_task.py`): registra o que a fila não guarda. Dados de Zapia e Notebook são autorrelato (confiança B).

**Regra permanente (30/11/2026): ao fim de todo procedimento de passagem entre sessões, entregue ao proprietário o prompt da próxima sessão, completo, no chat.**

## 1. Decisões e perguntas adiadas (o guard suspendeu as perguntas automáticas aos 51% de contexto)
1. ~~Mesclar o PR **#239**~~ **RESOLVIDO (30/11/2026):** mesclado em `main` = `12d3c509b7f19828392fa6b9b8272016db21ab7c`, CI verde (run 2689), confirmado no GitHub.
2. ~~Aprovar os **gates** de `state/BLOCOS.json`, a ordem **4, 3, 5** e o **CM no bloco 2**~~ **RESOLVIDO (30/11/2026):** aprovados expressamente por ele na pergunta automatizada da sessão do PR #240.
3. ~~Depois do merge e da CI da `main`: abrir o PR do bloco 4~~ **FEITO:** PR draft #240 (lote do bloco 4). **Pedido novo dele (30/11): item `PASSAGEM-AUDITORIA`** (seção 5) é o primeiro da fila.
4. Limiares de eficiência da Ponte (tempo por comando, taxa de paradas, atos por rodada) e a escolha do PP-05 (hook recorrente ou rodadas repetidas): **dele**; nenhum valor foi inventado.

**Lote do bloco 4 (PR #240):** head verificado `a77b87101e60e98771063f9e84add07c45308ee9`, CI verde (runs 141833965514 e 141833994375); auditoria `python scripts/passagem_auditoria.py --check` aprovada nas quatro fases no repositório real. Falta o **merge**, só por pedido expresso dele citando PR e head, com CI verde no head exato (um commit de documentação posterior muda o head: cite o vigente).

**Respostas dele (30/11/2026, PR #240):** (1) Code Owners: **ligar com bypass para ele**, ato dele em Settings; depois reler com `python scripts/protecoes_repo.py --ler` e atualizar o E76. (2) **Ligar o Dependabot de segurança** (ato dele); 0 aprovações de PR fica como está. (3) E-mail no histórico do git: **aceito**, sem reescrita. (4) O que não foi observado com o modelo real: **observar no uso real**, sem rodada paga.

**Respostas dele sobre sequência e limites (30/11/2026):** depois do merge do #240, seguir o **bloco 3 pelo PP-11** (PP-15 espera o pedido dele); entregar um **roteiro único dos atos dele** (P11, P12, PP-01, limiares da Ponte, PP-05) depois do merge; elevar a Ponte a n>=20 **só depois dos blocos 4, 3 e 5 e dos atos dele**; **manter o anexo do `entrada` até a Ponte** (revogar segue sendo ato dele).

**Merge e abertura do bloco 3 (30/11/2026):** #240 mesclado por pedido expresso dele (squash, `48f32b0e48dc5cc88a0732633589f2f75e36175f`, CI da `main` verde, run 141889809398); ele mandou abrir o **bloco 3 pelo PP-11** (PR #241, draft) com **só fonte oficial, citando página e trecho** (sem a retificação oficial, parar e registrar o que falta) e pediu o prompt da próxima sessão atualizado.

**Respostas dele (30/11/2026, PR #241):** continuar o PP-11 agora no #241; arquivar títulos do WORKFLOW como 1º passo (feito: `ARQUIVO_TITULOS_WORKFLOW_20261130.md`, 7 títulos, WORKFLOW em 62.848 bytes; outros títulos são travados por testes e ficaram intactos); até o PP-11 fechar, **avisar** (Tutor e cadernos) que a retificação nº 168 não está incorporada, sem bloquear; roteiro único dos atos dele **começando pelo que é rápido em Settings**.

**Merge do #241 e abertura do bloco 5 (30/11/2026):** #241 mesclado por pedido expresso dele (squash, `9908d08d67d7ba93e8d12232a3f16dc316448978`, CI da `main` verde, run 141955168180). Ele **aprovou o gate G3.3**, aceitou que E1, E2, E4 e E6 fiquem sem aviso na busca e mandou abrir o **bloco 5 pelo PP-10**, arquivando títulos do WORKFLOW antes (PR #242, draft). **G5.2 (reauditoria independente) depende de auditor externo: sem ele o bloco 5 fica 'executado', não 'validado'.**

**Merge do #242 e reabertura do bloco 5 (30/11/2026):** #242 mesclado por "Mesclar" (squash, `06c7e2e88ad195ae74ac55bd512e7c20fe1c01ad`, CI da `main` verde, run 141974521029); **só continha o recibo**, sem trabalho de engenharia: este lote (#243) **não deve ser mesclado antes de haver PP-10 real**. Respostas dele: abrir o lote, arquivar títulos e só então o PP-10; G5.2 **segue sem auditor e fica 'executado'**; roteiro dos atos começando pelo rápido em Settings; decisões de risco a tratar: `ALERTA-DOC-01`, revisão humana da retificação nº 168 e a triagem das 54 issues do `entrada`. **Divergência:** o arquivamento de títulos **não rendeu**: os títulos longos que restam (L2, E2, E3, E1, S22, HOOK2) são travados por testes; o WORKFLOW está com cerca de 63,3 KB de 63,5 KB. Liberar espaço exige alterar esses testes (decisão dele) ou encurtar `deferred_pull_requests` (5 KB, lido por gate e testes).

**Decisões dele (30/11/2026, PR #243):** (1) **WORKFLOW:** ajustar os testes que travam os títulos de E1, E2, E3, L2, S22 e HOOK2 (passam a ler o texto integral de um arquivo) e só então arquivar esses títulos (cerca de 2 KB); mexe só em testes e no WORKFLOW. (2) **PR #243:** só mesclar com PP-10 real, **mesmo que ele diga "Mesclar"** (avisar que o lote está vazio e pedir confirmação). (3) **Edital:** pesquisar **Boletim e DOU** para o `ALERTA-DOC-01` (frente nova do bloco 3, só fonte oficial com página e trecho, reabre o bloco) **e** ele vai **revisar os 8 efeitos** da nº 168 para eu promovê-la a `verified_amendments` (ato dele: a revisão; depois eu atualizo `fontes_oficiais.json`, o validador e os testes). (4) **Issues do `entrada`:** não agora.

**Limite do guard de contexto: 55% (pedido dele em 30/11/2026).** `.claude/context-guard.json` passou a ter `threshold: 0.55` (o padrão do script segue 0,5 para outros projetos); teste com 52% e 54% sem armar e 56% armando. **Não observado:** o limite de 55% no `claude` real (o de 50% foi observado ao vivo nesta sessão); documentos antigos (E84, este registro) ainda citam 50%. A mudança entrou no PR #243 (bloco 5) **sem ser da mesma frente**; ela é decisão dele e não conta como PP-10.

**Respostas dele (30/11/2026, PR #243):** selar de novo o prompt; ordem no #243: **primeiro ajustar os testes que travam títulos (e arquivar), depois o PP-10**; ele revisa os 8 efeitos da retificação nº 168 **antes da próxima sessão** (ato dele; eu promovo depois); ele **liga agora** Code Owners com bypass e o Dependabot (ato dele em Settings). **Releitura às 16:28Z de 30/11: nenhuma proteção mudou ainda** (revisão de Code Owners não exigida, Dependabot desligado); reler com `python scripts/protecoes_repo.py --ler` quando ele avisar que ligou e atualizar o E76.

## 2. Atos do proprietário (nada disto a sessão resolve sozinha)
Revogar o anexo de escrita do `entrada` ao fim da unificação (causa provável da pasta de trabalho virar `/home/user`); **P11** (leitura do desempenho real no TEC, só leitura); **P12** (janela do piloto; o atalho "Mesclar" não vale); **PP-01** (rótulo formal da n1e, Termux); revisar termos e contrato do Tutor (PP-12); rubrica de 30 a 50 respostas (PP-06); acesso às configurações do repositório (PP-16); pedido para disparar a sonda FAPEC (PP-15); pedido expresso "Criar a tarefa S22" e um horário.

## 3. Limites e o que NÃO está provado (consolidado; fontes entre parênteses)
- A ponte Tutor → Zapia → Gemini → Coach: **n = 1 por prompt** (G4 exige n ≥ 20), autorrelato B; rodada `n1i`: 1 de 3 conferida (fonte recusada por `SEM_CITACAO_ABERTA`, questão parada por `CONTA_ERRADA`, causa desconhecida) (E83, E83A).
- O **despertar** da rotina pelo `RESP eng-9NNN` **não foi observado**; ela confere ids de ENG, não a rodada N1X (E83).
- O Coach **não consumiu** a entrada gerada; a fidelidade pedagógica não foi medida (E83A).
- **Guard de contexto:** atuou ao vivo aos 51,4% (armou, `seal` aceito); **não observados** o `Stop` bloqueado no limite real e a entrega do prompt selado a uma sessão nova; a janela real é ≥ ~514 mil tokens (se é 1M exato, não verificado) (E84).
- Hook de perguntas: provado no `claude` real só com `next_task.py` falso e sem resposta do modelo; n = 1 (E84). A R2 do hook do canal é heurística de frases (E80, E81).
- A Zapia não lembra de execuções, inventa códigos de parada e já perdeu ativações por e-mail (2 de 6) (E81).
- **E90 (PASSAGEM-AUDITORIA):** ver a seção 5; o Stop bloqueado por falta de entrega no chat **não foi observado com o modelo real**.
- Gaps conhecidos **não corrigidos**: "fatos do git" do fallback do guard dizem `(sem git)` em repositório sem commit; o conferidor exige citação na fonte, mas o hook diz "sem citação não é erro" (E83).
- Classificação por bloco é minha, por tema; **os 117 itens da fila não foram lidos inteiros** (auditoria de 30/11).

## 4. Riscos e saneamento
- **Só no container (perde-se ao reclamar):** `~/.claude/settings.json` (plano B; regenerável com `python scripts/hooks_usuario_plano_b.py --apply`) e `~/.claude/handoffs/` (prompt selado). Nada disso é fonte de verdade.
- **`state/WORKFLOW.json` com 62,9 KB de 63,5 KB** (limite do START): o próximo item de fila exige arquivar títulos de itens já feitos (`ARQUIVO_TITULOS_WORKFLOW_*.md`, texto integral preservado).
- **`entrada` (privado):** 3 branches `claude/adoring-turing-*` e **54 issues abertas** (ASK 2, ENG 21, N1X 10, RESP 18, SINAL 3): triagem é decisão dele; **não abrir issue `SINAL`; não fechar nem comentar a #36**.
- **Repositório:** as branches `archive/pre-saneamento-20261105/*` são arquivo intencional; `deferred_pull_requests` e P1 a P10 ficam no WORKFLOW porque gate e testes os leem.
- **Hooks da Zapia (autorrelato B):** ENG `9f622bbf`, ASK `5f3b9d88` (mantido por decisão dele), N1X `6894e510` (atualizado em 30/11, 3933 caracteres); `4860379b` e `74931572` desabilitados. Nunca pôr marcadores `{{…}}` em texto de hook.
- **Armadilhas:** `claude_context_guard_install.py` **não tem `--help` (instala)**; sem `(#N)` no assunto de commit da branch; abrir o PR seguinte só depois da CI da `main`; nunca `preparar` depois do `colocar`; não tocar `agents/`, `AGENTS.md`, `PRODUCT.md`.
- Limpo em 30/11: rascunhos de `/tmp/claude-0` e os diretórios de kit `n1h` e `n1i` (os `meta.json` conferidos idênticos aos do `entrada`).

## 5. Pedido do proprietário (30/11/2026) para o hook de contexto: item `PASSAGEM-AUDITORIA` (primeiro da fila, depois do merge do #239)
Hoje o guard só **manda** persistir e **sela** um prompt validado por forma (3 seções, tamanho mínimo, fatos do git anexados); não verifica documentos, limites nem pendências, e o prompt fica só no container. O que o proprietário quer: o fechamento passa a ser **primeiro uma auditoria**, nesta ordem, com verificação por código:
1. **Atualização documental:** `bootstrap --mode engineering`, `single_flow_gate`, `governance_sync_gate`, `doc_cohesion` e `roadmap_gate` verdes; ponteiro do HANDOFF coerente com a `main` e com o PR ativo.
2. **Persistência inter sessões** de limites, pendências e riscos: este arquivo atualizado e conferido (cada item da fila pendente, cada ato dele e cada "não provado" ou está aqui/na fila, ou o selo é recusado).
3. **Saneamento:** árvore limpa e enviada, sem artefato só do container que importe, sem item "resolvido" sem entrega.
4. Só então **selar** o prompt, que deve apontar para este arquivo.
5. **Entregar o prompt ao proprietário no chat** (regra permanente dele, 30/11/2026): ao fim de todo procedimento de passagem, a sessão cedente cola o texto do prompt selado na resposta final, completo e em bloco de código, além de gravá-lo; sem isso a passagem não está concluída.
Pontos de código previstos (a decidir no PR próprio, com aprovação dele para `scripts/claude_context_guard.py` e `.claude/`): `seal` com gates configuráveis no `.claude/context-guard.json`, um script de auditoria de passagem do projeto, teste com contraprova e uma rodada no `claude` real. **Estado (30/11/2026, PR #240): FEITO**, ver abaixo.

### PP-14 (E74): FEITO no PR #240
E-mails pessoais decorativos mascarados e gate `scripts/email_gate.py` com lista fechada de 12 exceções funcionais (`config/emails_excecoes.json`); o e-mail **segue no histórico do git** e nas exceções (custo aceito por ele em 29/11); ver `docs/governanca/E74_MASCARAMENTO_DE_EMAILS.md`.

### PP-15 (E75), BUSCA-RETIFICACAO (E73) e bloco 3 validado (E87): FEITOS no PR #241
PP-15: disparo manual autorizado por ele; execução 46443642620 `success`, JSON lido do log (`no_change_observed_on_single_page`); a sonda marcou `needs_manual_review` em 25 e 28/11 (uma página só; o retorno a `success` em 29/11 é inferência). BUSCA-RETIFICACAO: a busca do edital avisa os trechos retificados (`p10`, `p13`, `p29`, `p46`); **não avisa** os efeitos que só acrescentam texto (E1, E2, E4, E6). **Gate G3.3: aprovado por ele em 30/11.** Respostas dele (30/11): disparar a sonda agora; busca cobrir a retificação; retificação segue **candidata** (revisão humana adiada); `ALERTA-DOC-01` **mantido aberto**. Validação: `docs/governanca/E87_BLOCO_FONTE_EDITAL_VALIDADO.md`; falta o merge do #241.

### PP-11 (E72): FEITO no PR #241
A retificação nº 168 está em `edital/retificacoes/` como **fonte separada** (texto literal por página, hashes, 8 efeitos, cotejo com o consolidado oficial) e `scripts/retificacao_edital.py --check` a verifica; o canônico e `edital/fontes_oficiais.json` ficaram **intocados** (`verified_amendments` segue vazio: adoção normativa exige revisão humana). **Divergências abertas:** o canônico ainda traz o texto antigo (Resolução nº 426, ordem antiga de desempate): o Tutor deve **avisar**; `ALERTA-DOC-01` segue aberto (a nº 168 não muda essas datas); `search_edital.py` e os índices **não** cobrem a retificação; o hash prova bytes baixados, não equivalência com o oficial; o cotejo com o consolidado é por trechos, não um diff completo. Ver `docs/governanca/E72_INCORPORACAO_RETIFICACAO_168.md`.

### PP-17 (E77): FEITO no PR #240
Um módulo (`scripts/estado_perguntas.py`) para o hook e o script; comparação pela chave (tarefa, PR, situação, id do próximo); o script recusa estado que o hook não lê; rodadas com o `claude` real (`docs/governanca/E77_EVIDENCIA_PERGUNTAS_20261130.json`). **Não observado:** a resposta do modelo à pergunta e o estado real do repositório no `claude` real. O bloco 4 fecha com o PP-16 (abaixo).

### PP-16 (E76): FEITO no PR #240 e bloco 4 validado (E88)
Leitura de 30/11/2026 (token da sessão, só leitura): `main` protegida (check `validate` strict, sem force push, regras para administradores, conversas resolvidas), secret scanning e push protection ligados, CODEOWNERS válido. **Lacunas dele:** revisão de Code Owners não exigida, 0 aprovações de PR exigidas, Dependabot de segurança desligado. **Não lido:** permissões de Actions e PR de fork. O bloqueio "acesso dele" do WORKFLOW **não valia para a leitura**. Validação do bloco: `docs/governanca/E88_BLOCO_GOVERNANCA_VALIDADO.md`; falta o merge (ato dele, citando PR e head).

### Estado do item (E90)
**FEITO** em `scripts/passagem_auditoria.py`, `seal_gates` e `entregar_prompt_no_chat` em `scripts/claude_context_guard.py` e `.claude/context-guard.json`, testes em `tests/test_passagem_auditoria.py`, desenho e evidência em `docs/governanca/E90_PASSAGEM_AUDITORIA.md` e `docs/governanca/E90_EVIDENCIA_PASSAGEM_20261130.json`. O selo agora exige, por código: gates documentais verdes, registro atualizado no ciclo e coerente com a fila, árvore limpa e enviada, e prompt apontando para este arquivo; depois do selo, o Stop só libera quando o prompt aparece na resposta do assistente (regra permanente dele: colar o prompt no chat, completo, em bloco de código).
**Limites do E90 (não provado):** o Stop bloqueado por falta de entrega só tem prova sintética (nas rodadas reais o modelo colou no mesmo turno); a auditoria não prova que o registro seja verdadeiro ou completo; a heurística de entrega pode bloquear um prompt parafraseado até `max_stop_blocks`; o limite real de 50% e a entrega a uma sessão nova seguem não observados.
