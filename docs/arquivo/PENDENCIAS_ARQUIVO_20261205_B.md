# Arquivo de `memory/PENDENCIAS_ABERTAS.md`, itens PP feitos (seção 5)

**Texto movido sem alteração pelo lote AUD-02 (05/12/2026). Histórico, não estado vigente.**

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

