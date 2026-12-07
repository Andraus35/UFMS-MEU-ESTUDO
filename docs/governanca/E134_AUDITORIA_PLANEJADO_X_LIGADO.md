# E134 — Auditoria do planejado x ligado para o piloto (06/12/2026)

**Registro de engenharia, não contrato.** Pedido do proprietário: o piloto deve revelar o que só está documentado e o que já está ligado e funcionando, e nenhum insumo documentado pode se perder sem tarefa. Fonte de verdade: `config/piloto_auditoria.json`, conferido por `python scripts/auditoria_piloto.py --check` (existência dos caminhos, coerência do estado, tarefa `PIL-*` na fila para todo item não provado). A tabela abaixo é gerada por `--md` e um teste confere que está atualizada.

## Achados principais (leitura da auditoria)
1. **O que só está documentado (nenhum código):** frases "Iniciar estudos" e "finalizar estudos" e a operação de relatório (E3, TUT-04); gravação contínua de resultado (PIPE-04); leitura de desempenho real do TEC (TEC-02); **treino adversarial do Coach (COA-03)** e **perfil da FAPEC com provas identificadas (COA-04)**.
2. **"Adversarial" no código não é o treino do Coach.** `scripts/benchmark_adversarial.py` testa a busca no edital; não existe gerador nem validador de questão adversarial (as 6 técnicas da S17-R8). A tarefa `PIL-07` cobre isso e é a única livre, sem ato dele.
3. **Código só com teste sintético (nunca rodou no real):** entrada manual do piloto (PIPE-02), leitura da projeção pelas sessões (PIPE-03), START do Tutor (TUT-01), prescrição (TUT-02), validação de contagens (TUT-03), entrega e disparo da Zapia (ZAP-02, ZAP-03), rotina do Coach e IMC (COA-01, COA-02), conversor do TEC e top 10 (TEC-03).
4. **Provado no real, com limite:** portão até o privado (só evento sintético, PIPE-01), canal e hooks (autorrelato B, ZAP-01), prompt ao Notebook (n=15, GEM-01), Estúdio (G9C.3 não verificado, GEM-02), lista de cadernos do TEC (autorrelato B, TEC-01). **Nada está PROVADO_REAL por leitura de volta independente.**
5. **Falha real achada na validação de ponta a ponta:** a ordem do histórico por caminho reprovava eventos válidos (corrigida, lote PILOTO-ORDEM).

6. **Zapia no fluxo (pedido dele, 06/12/2026):** o `piloto.sh` entrega o resultado com o `zapia token` no lugar da Zapia, então a Zapia NÃO intermedia a volta (PIPE-05, documentado e sem código). O gate `scripts/piloto_ponte.py` (ZAP-04) torna isso verificável: contra o `entrada` real, GEMINI e TEC passam com ressalva de autorrelato, IDA é GAP (não existe `comandos/entregas`) e VOLTA é GAP por desenho.

## Tabela (gerada)
<!-- AUDITORIA:INICIO -->
# Auditoria planejado x ligado (gerada por `scripts/auditoria_piloto.py --md`)

Contagem: DOCUMENTADO 4, CODIGO_OFFLINE 13, PROVADO_REAL_PARCIAL 5, PROVADO_REAL 0; total 22.

| Item | Componente | Plano | Estado | Etapa do piloto | Tarefa | Limite |
|---|---|---|---|---|---|---|
| PIPE-01 | pipeline | S6-R4 portao de promocao ate o historico privado | **PROVADO_REAL_PARCIAL** | F6 | PIL-02 | so evento sintetico (18/11/2026); nenhum resultado real |
| PIPE-02 | pipeline | S11-R5 entrada manual do resultado real (recomendacao e tentativa) | **CODIGO_OFFLINE** | F4 | PIL-02 | so com gh falso (sem curl: a entrega agora passa pelo canal ENTR) |
| PIPE-03 | pipeline | S6-R9 e C6: Tutor e Coach leem a projecao do privado | **CODIGO_OFFLINE** | F7 | PIL-04 | nenhuma sessao tem acesso hoje; so repositorio falso |
| PIPE-04 | pipeline | S7-R11 gravacao continua (flag personal_results_writes_enabled) | **DOCUMENTADO** | POS | PIL-06 | flag falsa e exigida pela CI; decisao separada dele |
| TUT-01 | tutor | S2 START de 4 arquivos pelo ponto de entrada controlado | **CODIGO_OFFLINE** | F1 | PIL-02 | broker e biblioteca; nenhuma sessao real de Tutor o usou |
| TUT-02 | tutor | F2 plano e prescricao do caderno do dia | **CODIGO_OFFLINE** | F2 | PIL-02 | disponibilidade de questoes nao verificada; sem desempenho real |
| TUT-03 | tutor | F5 validar contagens e convencao antes de aceitar | **CODIGO_OFFLINE** | F5 | PIL-02 | so fixtures sinteticas |
| TUT-04 | tutor | E3 frases 'Iniciar estudos' e 'finalizar estudos' e pedido de relatorio | **DOCUMENTADO** | F1 | PIL-03 | texto aprovado, nao aplicado: nao ha comando nem evento de inicio no esquema |
| ZAP-01 | zapia | E49 canal de engenharia e hooks por operacao (ENG, N1X, CAT, TEC) | **PROVADO_REAL_PARCIAL** | F1 | PIL-02 | autorrelato B da Zapia; hook por e-mail nao atualiza hook |
| ZAP-02 | zapia | F1 ida: comando validado vira notificacao na Zapia com recibo | **CODIGO_OFFLINE** | F9 | PIL-02 | ZAPIA-LIGAR bloqueado; notificacao real nao provada em escala |
| ZAP-03 | zapia | S19 e S20 gatilhos, agendamentos e rotina automatica | **CODIGO_OFFLINE** | F9 | PIL-04 | disparo automatico nao provado (eng-0027 a 0032 sem resposta) |
| COA-01 | coach | S8 rotina diaria, lembretes e acompanhamento | **CODIGO_OFFLINE** | F9 | PIL-05 | o Coach nunca rodou numa sessao real |
| COA-02 | coach | S18 modulo de motivacao (IMC) com gates | **CODIGO_OFFLINE** | F9 | PIL-05 | gates testados; nenhuma intervencao real; escala nao validada |
| COA-03 | coach | S17-R8 treino adversarial contra as 6 tecnicas da banca | **CODIGO_OFFLINE** | F8 | PIL-07 | gerador e validador offline de itens sinteticos (gabarito por construcao, fonte de teste); nao reproduz o estilo de banca real, nao esta ligado ao Coach em sessao e nao prova ganho de desempenho |
| COA-04 | coach | S17 pesquisa na web de perfil da banca com evidencia (S17-R5) | **DOCUMENTADO** | F8 | PIL-07 | nenhum perfil da FAPEC com provas identificadas no repositorio |
| GEM-01 | gemini | S10 prompt do Tutor ao Notebook validado por codigo | **PROVADO_REAL_PARCIAL** | F8 | PIL-02 | n=15 execucoes reais, autorrelato B; G4 nao liberado |
| GEM-02 | gemini | B9C Estudio: formatos disponiveis e geracao de UM item | **PROVADO_REAL_PARCIAL** | F8 | PIL-02 | G9C.3 (mensagem com link) nao verificado; autorrelato B |
| TEC-01 | tecconcursos | S9 lista de cadernos do TEC pela Zapia, so leitura | **PROVADO_REAL_PARCIAL** | F4 | PIL-02 | eng-0035: 49 cadernos, autorrelato B; nao conferido contra a tela |
| TEC-02 | tecconcursos | S9 e D-14 leitura do DESEMPENHO real (acertos por assunto) | **DOCUMENTADO** | F4 | PIL-06 | o canal recusa desempenho (DESEMPENHO_DO_ALUNO) e resultado individual nao pode ir ao repositorio sem a etapa B |
| TEC-03 | tecconcursos | S9-R6 conversor da exportacao do TEC e S16 top 10 por materia | **CODIGO_OFFLINE** | F4 | PIL-06 | amostras preliminares nao versionadas; sem exportacao real de desempenho |
| PIPE-05 | pipeline | S5-R7 e S20 P5: a Zapia devolve o resultado do estudante a fila `entrada` (estudante -> Zapia -> agentes) | **CODIGO_OFFLINE** | F4 | PIL-04 | canal ENTR (o dono grava a entrada e o pedido, a Zapia copia para a fila e responde com eco) so em codigo e testes com a Zapia simulada; o hook ENTR ainda nao foi criado por ele, nenhuma entrega real passou e a copia ser da Zapia segue autorrelato B |
| ZAP-04 | zapia | Ponte efetiva: a Zapia no caminho de cada elo (Gemini, TEC, ida e volta), conferida por codigo | **CODIGO_OFFLINE** | F9 | PIL-02 | o gate confere artefatos que so existem se a Zapia executou (eco, hash, recibo); contra o entrada real: GEMINI e TEC passam com ressalva de autorrelato, IDA e GAP (nao ha comandos/entregas) e VOLTA e GAP por desenho |
<!-- AUDITORIA:FIM -->

## Limites
Prova coerência e existência dos artefatos, não que o código funcione no real nem que o autorrelato seja verdadeiro. Estados: DOCUMENTADO (só texto), CODIGO_OFFLINE (código e teste sintéticos), PROVADO_REAL_PARCIAL (rodou no real com limite), PROVADO_REAL (rodou no real, conferido por código e por leitura de volta).
