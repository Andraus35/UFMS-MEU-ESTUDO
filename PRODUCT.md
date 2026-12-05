# PRODUCT — UFMS MEU ESTUDO

Versão: 1.0 · Aprovado pelo proprietário em 07/11/2026 · Mudança somente por PR com aprovação humana

## 0. Como ler

- **Ordem do START de engenharia:** `AGENTS.md`, `ROADMAP.md`, `PRODUCT.md`, `memory/HANDOFF.md`, `state/CURRENT.json`, `state/WORKFLOW.json`. O START de estudo (Tutor e Coach) não inclui este arquivo.
- **Precedência em conflito:** `AGENTS.md` (segurança e contrato do agente) > `PRODUCT.md` (o que construir e por quê) > `ROADMAP.md` (fila e criticidade) > `docs/` (detalhe e histórico).
- **Este arquivo não contém estado.** Fila, status, tarefa ativa, PR e SHAs vivem em `ROADMAP.md`, `state/WORKFLOW.json` e `memory/HANDOFF.md`. Se precisar de um deles aqui, aponte; não copie.
- **Não duplicar:** onde já existe documento, apontar para ele (seção 10).
- **Dúvida ou divergência:** perguntar ao proprietário e corrigir por PR. Não inventar dado, integração, decisão nem acesso.
- **Termos ambíguos:** ver o glossário (seção 9), em especial "caderno" e "Gemini Notebook".

## 1. Propósito

Assistente de estudos por questões, de uso pessoal e de um único usuário (o proprietário), para os cargos UFMS 523 e 324 do Edital PROGEP/UFMS 152/2026, banca FAPEC. Ele persiste o contexto entre sessões e entre modelos, decide o próximo caderno, confere os resultados devolvidos e conduz revisões. Datas e pesos da prova: `config/concursos.json`. Edital: `edital/INDEX.md`.

## 2. Atores e responsabilidades

| Ator | Papel | Não faz |
|---|---|---|
| Estudante | cria e resolve cadernos no TEC Concursos ou Qconcursos, devolve resultados, aprova mudanças estruturais e merges | — |
| Tutor (persona Aragonê) | agente que **decide**, com base no harness, o que estudar, o caderno a recomendar, a validação de resultados e o conteúdo da revisão; emite os comandos e os prompts que a Zapia executa | executar ferramentas por conta própria, receber credenciais |
| Coach (persona Carter) | agente que **decide**, com base no harness, o acompanhamento, as mensagens e os lembretes; emite os comandos que a Zapia executa | executar ferramentas por conta própria, receber credenciais |
| Zapia | **interface** entre o proprietário e os agentes Tutor e Coach, e **executora** das ferramentas (GitHub pela API REST, Gemini Notebook pela interface web, Calendar, Tasks e mensagens); guarda as credenciais; **só executa comandos do Tutor e do Coach, e só dentro das diretrizes do harness**; os prompts enviados ao notebook vêm do Tutor ou do Coach, nunca dela; não há MCP de GitHub nem de Notebook conectado (E-01) | decidir, criar conteúdo pedagógico, escolher o que estudar, redigir prompts de revisão ou mensagens por conta própria, gravar ou enviar algo sem comando de um agente, ir além das diretrizes do harness |
| Harness (este repositório) | fonte de verdade persistente: regras, validadores, edital indexado, fila, prescritor, pontuação de simulados, insumos e validador do prompt de revisão | executar ação externa por conta própria |
| Gemini Notebook | ambiente de revisão e fonte de método (NotebookLM); recebe, por meio da Zapia, o prompt do Tutor ou do Coach e devolve a revisão | ser fonte normativa do edital, guardar dado pessoal além do prompt mínimo |
| TEC Concursos e Qconcursos | plataformas de questões, operadas pelo estudante | — |
| Agentes construtores (Claude, GPT e outros) | constroem e auditam o harness, sempre por PR | operar estudo real, receber credencial de escrita pessoal, mesclar |

## 3. Fluxo ponta a ponta

- **F1 Iniciar:** o proprietário fala com a Zapia, que encaminha ao Tutor; o Tutor faz o START de estudo (4 arquivos, pelo ponto de entrada controlado) e identifica a situação: nada pendente, caderno pendente ou resultado a processar.
- **F2 Recomendar:** o Tutor entrega ao Coach o plano de estudos (D-11) e decide, com a fila determinística e a prescrição do harness (assunto, nível, filtros em camadas, quantidade, justificativa), o caderno do dia; a Zapia apresenta um caderno principal ao proprietário. Nunca afirma disponibilidade de questões.
- **F3 Resolver:** o estudante cria e resolve o caderno na plataforma.
- **F4 Devolver:** o estudante estuda no TEC Concursos e no Qconcursos. Primeira opção (D-14): o agente lê os cadernos e as estatísticas da conta do proprietário, em modo leitura, nas condições da D-14. Alternativa: o estudante entrega, pela Zapia, a exportação do caderno de desempenho ou, quando não houver, total, acertos, erros, data e resultado por tópico.
- **F5 Validar:** o Tutor aplica o contrato de ingestão do harness (coerência de contagens, escopo, convenção de contagem); inconsistência é recusada ou esclarecida, nunca corrigida em silêncio.
- **F6 Registrar:** o Tutor emite o comando de registro, a Zapia entrega o dado na fila e o fluxo de Actions grava o evento no repositório privado, sob os controles P1 a P9 do ADR-013 (D-02, D-25); o que violar as diretrizes do harness é recusado. Sem todas as condições cumpridas, o resultado fica pendente e não é declarado registrado.
- **F7 Reavaliar:** o harness recalcula evidência (E0 a E4) e fila; o Tutor decide a nova intervenção; o que é desconhecido permanece desconhecido.
- **F8 Revisar:** o Tutor elabora o prompt de revisão a partir dos insumos do harness, do edital, do cronograma da prova e do que foi estudado por questões (D-08); o harness valida que o prompt é mínimo e exige fonte verificada; a Zapia o envia ao Gemini Notebook pela interface web (E-01) e devolve a resposta ao Tutor, que confere a fonte e a entrega ao estudante; o harness guarda só metadados (assunto, data, fonte).
- **F9 Acompanhar:** o Coach acompanha o proprietário diariamente no plano, decide as mensagens e os lembretes e comanda a Zapia a enviá-los, dentro de rotina previamente autorizada, com limites, idempotência e readback.
- **Simulados:** pontuação ponderada e comparabilidade conforme `docs/pedagogia/PROTOCOLO_SIMULADOS_v1.4.md`; nunca declarar aprovação.

## 4. Fronteiras de dados

- **Repositório público (este):** regras, código, edital, fixtures sintéticas. Nunca dado pessoal.
- **Repositório privado `Andraus35/ufms-meu-estudo-dados`:** resultados e eventos, somente depois de criado pelo proprietário, com consentimento registrado e controles P1 a P9; só o fluxo grava (D-25). A fila `ufms-meu-estudo-entrada` (privada) recebe o que a Zapia entrega.
- **Gemini Notebook:** recebe só o mínimo do prompt (assunto, lacuna, método, exigência de fonte). Enviar dado a terceiro é ação sensível, e a retenção na conta do Gemini não foi verificada (E-06, OPEN-05).
- **Em lugar nenhum:** CPF, documentos, credenciais, tokens, exports brutos, capturas de tela, comentários de professores, mapas, comentários de alunos e vídeos do TEC, ou texto integral de questões, **salvo a exceção da D-33** (enunciado e alternativas de questão de prova de banca identificada, só no Notebook privado).

## 5. Decisões do proprietário

- **D-01 (07/11/2026):** repositório privado separado `Andraus35/ufms-meu-estudo-dados`. A criação é ato do proprietário.
- **D-02 (07/11/2026; emendada pela D-25):** a Zapia, como executora, grava os resultados desde o início, **só por comando do Tutor** e dentro das diretrizes do harness, pela API REST do GitHub com credencial própria dela. Revisa a decisão anterior de que o proprietário gravaria manualmente. A habilitação continua condicionada aos controles P1 a P9, à resolução de OPEN-01 e OPEN-02 e a PR próprio com aprovação humana; até lá `personal_results_writes_enabled` permanece `false`.
- **D-03 (07/11/2026):** retenção até a prova mais 30 dias; revogação efetiva é apagar o repositório privado inteiro.
- **D-04 (07/11/2026):** texto de consentimento **v2** aprovado, sem ajustes (texto no ADR-013); substitui o v1. Ele cobre a Zapia e o Google e informa que apagar o repositório privado não elimina as cópias nesses serviços (E-09).
- **D-05 (07/11/2026):** o prompt de revisão vem do Tutor ou do Coach, com insumos e validação do harness; a Zapia apenas o envia ao Gemini Notebook e só metadados voltam ao repositório. O mecanismo observado é a interface web, não MCP (E-01); a escolha do mecanismo por parte do proprietário precisa ser reconfirmada.
- **D-06 (07/11/2026):** o recorte GP-3-MVP8 foi aceito como cobertura técnica mínima sintética.
- **D-07 (07/11/2026):** este arquivo é leitura obrigatória no START de engenharia, como 3º arquivo.
- **D-08 (07/11/2026):** o Tutor cria o material de revisão com base no edital, no cronograma e no que foi estudado por questões no TEC Concursos e no Qconcursos. Palavras do proprietário; "cronograma" é entendido como o da prova no edital, e o harness não impõe cronograma de estudo (interpretação a confirmar, OPEN-07). Alinha-se à memória da Zapia (E-08).
- **D-09 (07/11/2026):** o proprietário criará para a Zapia um token fine-grained restrito a este repositório, com expiração; o repositório privado de dados terá outro token, separado, depois de criado. Até a verificação (PR-010), o alcance atual do token (E-03) permanece risco conhecido.
- **D-10 (07/11/2026):** a Zapia é **apenas a interface** entre o proprietário e os agentes Tutor e Coach e a executora das ferramentas. Os agentes decidem com base no harness do repositório e executam por meio da Zapia, que se conecta ao NotebookLM com o prompt vindo do Tutor ou do Coach, e não de si mesma. A Zapia fica **restrita às diretrizes do harness e aos comandos do Tutor e do Coach**. Corrige a descrição anterior deste arquivo, que atribuía à Zapia os papéis de Tutor e Coach (E-10).
- **D-11 (07/11/2026):** o plano de estudos entregue ao humano segue o Método 4.2 (Prof. Rafael Barbosa) e a revisão espaçada em 7, 15 e 30 dias, como padrão que o Tutor pode ajustar com justificativa. O repositório não tinha essa especificação; ela foi criada em `docs/pedagogia/PLANO_DE_ESTUDOS_METODO_4_2_E_REVISAO_7_15_30.md` e implementada em `scripts/study_plan.py`. Exige emenda do `AGENTS.md` e de `rules/`, que consta do PR que registra esta decisão.
- **D-12 (07/11/2026; acesso ao Notebook emendado pela D-26):** os agentes são criados agora, com perfis em `agents/`. O **Tutor** cuida do ensino, do aprimoramento do estudo, da revisão, da fixação, da busca na memória e das técnicas de estudo; o **Coach**, da motivação, da organização dos estudos, das estatísticas de desempenho e das sugestões e recomendações. **O conteúdo é produzido apenas pelo Tutor.** O Tutor deve acessar o NotebookLM diretamente; a Zapia só faz a ponte se isso não for possível (prioridade ao acesso direto). O TEC Concursos e o Qconcursos fornecem cadernos e estatísticas que os agentes usam para conduzir revisões e melhorias; o humano exporta o caderno de desempenho e o entrega pela Zapia, que o grava no repositório. O ciclo vai até fechar o edital ou o conteúdo priorizado.
- **D-13 (07/11/2026):** o produto é um **harness cognitivo de uso pessoal com prova marcada**, não um sistema de software comercial: a prioridade é velocidade, sem burocracia. As especificações seguem a Spec Lean da Tech Leads Club **no que couber** (especificar o necessário, verificar o que é verificável, nada além). A pesquisa web fica para a etapa de especificação de cada uma, não para o planejamento. Há quatro especificações: método de estudo e revisão (S1), Tutor (S2), Coach (S3) e operação, que liga ferramentas, agentes e repositório (S4).
- **D-14 (07/11/2026):** o acesso direto do agente às plataformas TEC Concursos e Qconcursos é a **primeira opção** para obter cadernos e estatísticas; a exportação manual pelo proprietário é a alternativa. Condições: somente leitura; somente a conta do proprietário; sem alterar cadernos; nenhuma credencial entregue ao modelo nem gravada no repositório. A Zapia está **liberada** a acessar as duas plataformas (D-27). O que o agente ler vira dado não confiável, validado pelo contrato de ingestão (PR-016) como qualquer entrada.
- **D-15 (07/11/2026):** o mecanismo do acesso direto da D-14 **será escolhido na fase de especificação, depois de testar todas as possibilidades** (conector local por navegador com perfil dedicado, navegador do assistente do proprietário, navegador da Zapia, navegador na nuvem, suporte ou API oficial e exportação manual como linha de base), com os critérios de `docs/PLATFORMS.md`. Hipótese de partida, não decisão: conector local de leitura no computador do proprietário, no padrão de ponte local do repositório de referência, porque mantém a sessão fora do modelo e do repositório.
- **D-16 (07/11/2026):** toda especificação (S1 a S4 e as futuras) é feita pelo modelo enxuto da Spec Lean (D-13) e **começa por uma pesquisa obrigatória** de estado da arte, melhores práticas e benchmarks em repositórios públicos e em sites especializados em técnicas de estudo para concursos públicos, com fontes, data, grau de confiança e lacunas registrados (`docs/especificacoes/README.md`). Palavras do proprietário. Não há requisito sem essa pesquisa.
- **D-17 (07/11/2026):** o repositório se descreve: **não há prompt de retomada**. Qualquer sessão deve poder executar os trabalhos em sequência persistida, lendo apenas o repositório (estado do ciclo e fila de trabalho em `state/WORKFLOW.json`, procedimento em `docs/especificacoes/README.md`). Palavras do proprietário; o merge continua só por pedido explícito dele.
- **D-18 (09/11/2026; superada pela D-25):** o Tutor e o Coach **rodam no computador do proprietário**. As chaves privadas de assinatura dos comandos ficam ali, em arquivo local fora do repositório (modo 0600), geradas por `scripts/agent_keys.py`; no repositório entra só a chave pública, por PR, em `config/agent_public_keys.json`. Resposta do proprietário a uma pergunta de alternativas; não decide o canal até a Zapia (OPEN-09) nem prova a verificação de origem.
- **D-19 (09/11/2026):** a Zapia do projeto roda em uma **conta exclusiva**, criada só para esta automação e separada da conta pessoal do proprietário (palavras do proprietário: "Vou utilizar uma conta para o Zapia exclusiva para essa automação"). Consequências: memória, jobs, hooks, conectores e credenciais da conta pessoal **não valem** para o projeto; as evidências das rodadas 1 a 4 vêm da conta anterior e **precisam ser revalidadas** na conta nova; a conta nova começa só com o que o projeto exige (credencial própria de escopo mínimo, instrução persistente do perfil, nenhuma memória pessoal).
- **D-20 (09/11/2026):** configuração da conta exclusiva da Zapia (D-19), escolhas do proprietário: (1) **Google:** uma conta Google nova, só de estudos, sem e-mail, Drive nem dados pessoais, usada pela Zapia nova para o Notebook (Calendar e Tasks só se forem necessários); o acesso direto do Tutor ao Notebook por MCP não oficial **continua não decidido**; (2) **GitHub:** token fine-grained só deste repositório, com Contents em leitura, Issues em leitura e escrita e validade de 30 dias; o valor entra só pelo formulário seguro da Zapia; (3) **canal com o proprietário:** somente o app da Zapia por enquanto, o único canal com comprovante (E-05); (4) **conta antiga:** o token do projeto é revogado nela e a conta pessoal é mantida.
- **D-21 (15/11/2026, emendada pela D-28):** na conta exclusiva da Zapia, o proprietário **mantém Google Drive e Google Calendar** e exclui o Outlook; o app segue como único canal ("Mantenho drive e calendar apenas"). Emenda a D-20. Valem as proibições da seção 6. **Condição confirmada pelo proprietário em 15/11/2026 (relato, não verificado):** ambos estão na conta Google só de estudos. V8 e V9 exigem a frase `AUTORIZO` própria.
- **D-22 (15/11/2026):** o proprietário **dispensa a consulta ao suporte do TEC** da D-14 ("Não vou enviar. Dispensar pois o Zapia acessa meu TEC normalmente"); que a Zapia acessa a conta dele é relato, não verificado. Não implementa nem autoriza leitura: valem as demais condições da D-14, e a primeira leitura em conta real exige o mecanismo da D-15, os testes do PR-017 e aprovação expressa em PR.
- **D-23 (15/11/2026):** papéis do conteúdo de estudo. O **Tutor** (Claude em sessão de estudo) é o autor editorial: escreve o prompt e verifica o rascunho contra o edital e as normas. O **Gemini Notebook** gera só **rascunho** sob o prompt do Tutor. A **Zapia** só transporta, por comando assinado do Tutor. O Claude de engenharia não produz conteúdo de estudo. Só conteúdo `verificado` pelo Tutor, com fonte e trecho, chega ao estudante; a nota de 15/11 é rascunho.
- **D-24 (15/11/2026):** plano e resultados moram em **repositório privado**, o `ufms-meu-estudo-dados` (D-01); o público nunca recebe dado pessoal. Consentimento **v3** (plano e resultados) proposto no ADR-013, válido só aprovado em PR e registrado por ele (`ufms.sh consentir-v3`). O plano é gravado por ele (`ufms.sh guardar-plano`); a escrita automática de resultados segue desabilitada (P4, S7).
- **D-25 (17/11/2026):** execução e escrita, por decisão do proprietário ("não quero nada manual e local, quero tudo automatizado e em repositório"; desenho da S6 aprovado). Emenda a D-02 e substitui a D-18. (1) Tutor e Coach rodam em **sessões do app Claude na nuvem**, efêmeras, sem chave nem token no modelo; a assinatura local de `scripts/agent_keys.py` não vale na nuvem e a **origem do comando não é provada** (S6-R7): o desenho limita o dano, não a elimina. (2) A Zapia **entrega** o dado na fila do repositório privado `ufms-meu-estudo-entrada`; o **fluxo de GitHub Actions é o único escritor** do histórico em `ufms-meu-estudo-dados` (um arquivo novo por evento; correção é novo evento); a Zapia não grava resultado por comando. (3) Aviso de rejeição: app da Zapia no mesmo dia mais o e-mail do GitHub. A habilitação continua sendo PR próprio com aprovação (flag `false`).
- **D-26 (18/11/2026):** o Tutor usa o Gemini Notebook **só pela Zapia, como ponte** (resolve o OPEN-10); não há MCP, extensão, cookie nem credencial do Google para o Tutor. **Emenda a D-12:** a prioridade ao acesso direto cai. O comando é `enviar_prompt_notebook`; papéis e verificação em `docs/especificacoes/S10_NOTEBOOK_TUTOR.md`.
- **D-27 (18/11/2026):** (redação de 21/11/2026) o proprietário **liberou a Zapia** a acessar **livremente** o TEC Concursos, o Qconcursos e o Gemini Notebook com a sessão dele, **sem condição prévia**, sem cota de páginas ou de sessões e sem frase de autorização por uso. Continuam valendo por si a S9-R5 e a S9-R6 (saída mínima, dado não confiável, arquivo bruto fora do repositório) e a regra de somente leitura nas plataformas de questões.
- **D-28 (18/11/2026):** o proprietário **precisa do Outlook conectado** na conta exclusiva da Zapia (relato dele; a Zapia vê a conexão e não sabe quem a autorizou). **Emenda a D-21** só na exclusão do Outlook. **Finalidade não declarada:** a conexão **não autoriza** abrir, ler, enviar, apagar nem processar e-mail ou anexo; isso exige `AUTORIZO` própria, com finalidade e consulta mínima (seção 6, E-07), e nada disso passa ao modelo. O app segue como único canal. Pendente: ele declarar a finalidade.
- **D-31 (23/11/2026):** o proprietário **excluiu o `AUTORIZO` por mensagem** das automações entre Tutor, Coach, Zapia, TEC e Gemini (rotinas, lembretes, hooks, comandos). A aprovação da E26 é a autorização **permanente**, de escopo fechado, com travas, recibo e parada (`docs/governanca/E26_EMENDA_FIM_DO_AUTORIZO_NAS_AUTOMACOES.md`). **Mantém** `AUTORIZO` para ler e-mail (E-07) e os gates de dado pessoal.
- **D-32 (25/11/2026):** emenda a D-28 e a D-31, **texto aprovado pelo proprietário em 25/11/2026** (proposta do E34). O hook de Gmail da Zapia **pode ler, de e-mails de notificação do GitHub cujo assunto contenha `[Andraus35/ufms-meu-estudo-entrada] SINAL`, somente remetente, assunto e hora de recebimento**, para acordar a conversa depois de uma promoção. **Nunca** lê corpo, anexo nem outro e-mail, e nada disso passa ao modelo como instrução. O e-mail é só campainha: a Zapia então lê o `entrada` pelo HTTP com o token já provado. O fluxo do `entrada` abre a issue-campainha **somente depois de promover** comando, com título fixo `SINAL comando-promovido` e corpo vazio (`docs/governanca/E34_EMISSOR_PELO_FLUXO_E_EMENDA_D28.md`). O D-28 segue valendo para o Outlook (só o código de acesso ao TEC). Não autoriza ler e-mail fora desse filtro.
- **D-33 (05/12/2026):** decisão do proprietário (DEC-FLX-7, E118; aprovação expressa deste arquivo em 05/12/2026). **Emenda a D-26 e à regra de dados da seção 4, só no texto de questão.** O Tutor **pode** usar o **enunciado e as alternativas** de questão de **prova de banca identificada** (banca, ano e cargo, S17-R5) **apenas no Gemini Notebook privado**. **Continuam vetados** em qualquer lugar: comentário do professor, mapas, comentários de alunos e vídeos do TEC. **Texto de questão nunca vai** ao repositório público, a registro, handoff, log ou saída externa fora do Notebook. **Estado desta decisão:** **só este arquivo mudou**; S10-R3 e Emenda C1, S14-R8, `agents/`, guardrails e o filtro de código `texto_de_questao` **seguem vetando** até cada um ser aprovado e alterado (lote B9E, `docs/governanca/E128_B9E_LEVANTAMENTO_CONTRATOS_QUESTAO.md`); enquanto isso o comportamento vigente é o vetado. Riscos não decididos: termos do TEC, direitos das provas e conteúdo de áudio/vídeo gerado sobre questão (não verificável por código).

## 6. Não objetivos e proibições

- Plataformas de questões: acesso da Zapia livre à conta do proprietário (D-14, D-22 e D-27), somente leitura e sem credencial ao modelo.
- Não inventar questões, gabaritos, notas, cadernos, disponibilidade, resultados, citações ou fontes.
- Não conceder token de escrita pessoal a agente construtor, Tutor ou Coach; as credenciais ficam só com a Zapia, e o modelo dos agentes nunca as recebe. Não gravar credencial em arquivo ou prompt.
- Não permitir que a Zapia decida, gere conteúdo pedagógico, redija prompts de revisão ou mensagens, ou aja sem comando do Tutor ou do Coach (D-10).
- Não gravar dado pessoal no repositório público, nem com a flag de escrita ativada.
- Não consultar Google Calendar nem Tasks sem autorização específica para a consulta, e nunca de forma ampla (listar tudo): usar identificadores próprios e consultas mínimas (E-07).
- Não criar lembrete ou tarefa de uma atividade sem antes conferir, no estado do harness, que ela está pendente (E-07).
- Não declarar integração (Zapia, Gemini, agenda) sem prova; não confundir CI verde com eficácia pedagógica.
- Não declarar que apagar o repositório privado elimina todas as cópias dos dados: elas também existem na plataforma da Zapia e, no mínimo necessário, no Google (E-09).
- Não impor cronograma, meta universal ou intervalo de revisão fora do padrão do proprietário (D-11), que o Tutor pode ajustar com justificativa.
- Não ser produto multiusuário nem comercial.

## 7. Requisitos de produto

- **PR-001 START determinístico:** o START de engenharia lê este arquivo como 3º, com hash, e o gate de estrutura o valida. Aceite: `python scripts/bootstrap.py --mode engineering` lista `PRODUCT.md` na 3ª posição com SHA-256 e `python scripts/product_gate.py --check` passa. Elo: RM-00.
- **PR-002 Insumos e validação do prompt de revisão:** o harness fornece insumos determinísticos (assunto, lacuna, método, exigência de fonte) e valida o prompt que o Tutor ou o Coach elabora antes de a Zapia enviá-lo: exige fonte verificada, separa títulos citados mas não verificados e recusa dado pessoal além do mínimo. Aceite: testes com fixtures sintéticas, inclusive prompt com dado pessoal recusado e prompt sem fonte recusado. Elo: RM-09.
- **PR-003 Escrita no repositório privado por comando do Tutor:** o Tutor emite o comando; a Zapia entrega na fila e o fluxo grava, com validação P1 a P6, commit e readback (D-25). Aceite: provas P1 a P3 e P5 a P6 contra o repositório privado real, com OPEN-01 e OPEN-02 resolvidos. Elo: RM-08.
- **PR-004 Repositório privado criado e verificado:** Aceite: leitura autenticada devolve `private=true` e o consentimento v2 (D-04) fica registrado no repositório privado antes do primeiro evento (controle P3); dono: proprietário. Elo: RM-08.
- **PR-005 Metadados da revisão:** registro de assunto, data, fonte e proveniência (D-23), sem texto integral (o registro não guarda o texto da questão nem na exceção da D-33). Aceite: `scripts/review_provenance.py` e teste negativo que recusa texto integral. Elo: RM-09.
- **PR-006 Ciclo ponta a ponta real:** F1 a F8 com um resultado real e consentido, com readback. Aceite: relatório do ciclo e CI verde no HEAD. Elo: RM-08.
- **PR-007 Rotina do Coach executada pela Zapia:** mensagens e lembretes decididos pelo Coach e executados pela Zapia por comando dele, criados só depois de conferir no estado do harness que a atividade está pendente. Aceite: prova de autorização, idempotência e limites, e recusa de lembrete para atividade já concluída (falha real observada, E-07). Elo: RM-09.
- **PR-008 Simulados no fluxo:** pontuação e comparação de simulados usadas em F5 e F7. Aceite: `scripts/simulado_score.py` e `scripts/simulado_session.py` acionados nesses passos, com teste. Elo: RM-06.
- **PR-009 Retomada entre sessões e modelos:** estado reconstruído dos eventos e dos arquivos do START, nunca da conversa. Aceite: `python scripts/rebuild.py --check` passa e nenhum estado existe só em conversa. Elo: RM-00.
- **PR-010 Credencial mínima da Zapia (D-09):** token de escopo único por repositório, sem administração nem workflows e com expiração; o repositório privado usa credencial própria, sem alcance sobre o público. Aceite: o proprietário confirma o escopo nas configurações do GitHub e a Zapia comprova, em teste sintético, que a escrita fora do repositório designado é recusada. Elo: RM-08.
- **PR-011 START de estudo dos agentes:** como a Zapia não lê o repositório sozinha no início da sessão (E-05), o START de estudo do Tutor e do Coach é um procedimento explícito: obter o repositório e executar `python scripts/bootstrap.py --mode study`, informando os SHA-256 dos 4 arquivos. Onde os agentes rodam e como leem o harness é o OPEN-09; se a obtenção for delegada à Zapia, que executa Python (E-04) mas não tem Git (E-08), será por arquivo compactado via API, alternativa ainda não testada. Aceite: relatório com hashes iguais aos do repositório e teste do procedimento com fixture; é procedimento, não trava técnica. Elo: RM-00.
- **PR-012 Material de revisão pelo Tutor e acesso ao NotebookLM:** o Tutor cria ou usa um notebook próprio, alimentado com fontes públicas do edital, e elabora a revisão (D-08), pela Zapia (D-26). Aceite: teste sintético, sem dado pessoal, de criar o notebook, adicionar uma fonte de texto, enviar o prompt do Tutor, ler a resposta e abrir uma citação, com relatório do que funcionou; nada disso foi testado até hoje (E-08). Elo: RM-09.
- **PR-013 Contrato de comandos dos agentes para a Zapia:** esquema versionado e validado de comandos (operação permitida, parâmetros, destino, idempotência, origem), que a Zapia só executa se vierem do Tutor ou do Coach identificados e cumprirem as diretrizes do harness; caso contrário, recusa e registra. Aceite: esquema no repositório e testes que rejeitam comando fora do esquema, de origem desconhecida, com destino não designado e com dado pessoal além do mínimo (OPEN-09). Elo: RM-07.
- **PR-014 Perfis dos agentes Tutor e Coach:** perfis em `agents/` que separam as responsabilidades, sem estado e sem segredo. Aceite: `python scripts/agents_gate.py --check` passa (estrutura, ausência de estado e segredos, cada operação exclusiva em um só agente) e o bootstrap de engenharia o executa. Elo: RM-08.
- **PR-015 Plano de estudos padrão:** gerador determinístico do ciclo do Método 4.2 e das revisões em 7, 15 e 30 dias (D-11). Aceite: `scripts/study_plan.py` com testes de contraprova (ciclo 4/2/1, no máximo 120 minutos por disciplina, revisões nos intervalos, fase final, entradas inválidas) e padrões lidos de `settings.json`. Elo: RM-08.
- **PR-016 Ingestão da exportação de desempenho:** contrato de ingestão validado contra amostras reais anonimizadas do TEC Concursos e do Qconcursos (OPEN-11). Aceite: amostras reais, testes de contraprova e rejeição de arquivo fora do formato. Elo: RM-02.
- **PR-017 Leitura direta das plataformas:** acesso somente leitura ao TEC Concursos e ao Qconcursos pelo mecanismo escolhido na especificação (D-15), conforme `docs/PLATFORMS.md`. Aceite: testes com páginas sintéticas, recusa de domínio fora da lista e de operação de escrita, saída sem credencial nem HTML bruto, limite de taxa; nenhuma leitura em conta real antes da aprovação do proprietário (OPEN-12). Elo: RM-09.
- **PR-018 Pesquisa obrigatória nas especificações:** cada especificação em `docs/especificacoes/` tem a seção `## Pesquisa` com fontes e a linha de lacunas (D-16). Aceite: `python scripts/doc_cohesion.py --check` rejeita especificação sem a seção, sem link ou sem lacunas, com contraprova em teste. Elo: RM-09.
- **PR-019 Retomada sem prompt:** o estado real do ciclo e o próximo item da fila saem do repositório, sem rede e sem token (D-17). Aceite: `python scripts/next_task.py` informa se o PR registrado já foi mesclado (pelo histórico Git) e qual é o próximo item; `python scripts/record_merge_receipt.py` registra o recibo nos quatro documentos de estado; a checagem C8 de `python scripts/doc_cohesion.py --check` valida a fila; contraprovas em testes. Elo: RM-00.
- **PR-020 Rotas de sessão:** cada tipo de sessão (estudo, engenharia, escrita, governança e persistência) tem uma rota determinística que lista, em ordem, os documentos a ler (com SHA-256), as consultas sob demanda, as verificações a executar e as condições de parada (D-17). Aceite: `python scripts/session_route.py --intent <tipo> --run` executa a rota; a persistência pessoal resulta em `bloqueada` enquanto `personal_results_writes_enabled` for falso; a governança resulta em `requer_aprovacao_humana`; a checagem C9 de `python scripts/doc_cohesion.py --check` acusa rota que diverge de `settings.json` ou das regras de escrita do `AGENTS.md`; contraprovas em testes. Elo: RM-00.

## 8. Ordem de construção

Dependências, não status (o status vive no `ROADMAP.md`):

- **B1:** PR-001, PR-011, PR-019 e PR-020.
- **B2:** PR-004 (proprietário).
- **B3:** PR-002, PR-013, PR-014, PR-015, PR-017 e PR-018 (independentes, offline; a leitura em conta real do PR-017 depende de OPEN-12 e da D-22).
- **B4:** PR-003 (depende de B2, de PR-010 e de OPEN-01 e OPEN-02).
- **B5:** PR-005, PR-012 e PR-016 (dependem de B3; PR-016 depende também de OPEN-11).
- **B6:** PR-006 (depende de B4 e B5).
- **B7:** PR-007 e PR-008.

### Plano de trabalho enxuto

Cada especificação cabe em uma página: objetivo, entradas, saídas, regras, critérios de aceite verificáveis e limites. **Não duplicam** o que já existe: apontam para ele. Uma por vez, na ordem abaixo, cada uma como tarefa única do fluxo serial.

- **S1 Método de estudo e revisão:** `docs/especificacoes/S1_METODO_ESTUDO_REVISAO.md`; parte de `docs/pedagogia/PLANO_DE_ESTUDOS_METODO_4_2_E_REVISAO_7_15_30.md` e `scripts/study_plan.py`. Primeiro, porque o Coach depende do plano.
- **S2 Tutor:** `docs/especificacoes/S2_TUTOR.md`; parte de `agents/TUTOR.md`. Material de revisão, prompt ao Notebook e ajustes ao plano. Depende de S1.
- **S3 Coach:** `docs/especificacoes/S3_COACH.md`; parte de `agents/COACH.md`. Rotina diária, lembretes, estatísticas, mensagens e limites (não produz conteúdo). Depende de S1.
- **S4 Operação:** `docs/especificacoes/S4_OPERACAO.md`; parte de PR-013 e PR-017 (`docs/PLATFORMS.md`). Esquema de comandos, canal, caminho do desempenho até o repositório (PR-016), opções A a F e proibições de dados pessoais. Depende de S1 a S3.
- **S5 Harness da Zapia:** `docs/especificacoes/S5_ZAPIA.md`; parte de D-10, E-04, E-05 e E-10. START explícito, interface e executora, só comando válido, negar por padrão e relato com prova. Depende de S2 a S4.
- **S8 Rotina diária do Coach:** `docs/especificacoes/S8_ROTINA_COACH.md` (PR-007). Uma mensagem por dia, lembrete só de pendência, Radar só no GitHub e limites da Zapia. Depende de S3 a S5.

Regra de rapidez: o que depender do proprietário (token, repositório privado, exportações reais, data de início) não bloqueia o que é offline; avança-se pelo que já pode ser verificado.

## 9. Glossário

- **Caderno:** conjunto de questões criado pelo estudante no TEC Concursos ou Qconcursos.
- **Gemini Notebook:** ambiente de revisão no Gemini usado pela Zapia (por exemplo o notebook "Como estudar"). Não é caderno de questões.
- **`notebook_prescriber`:** prescreve cadernos de questões; não gera prompts para o Gemini.
- **Prescrição:** plano de caderno sem efeito externo. Recomendação, confirmação e execução são estados distintos.
- **Tutor e Coach:** agentes que decidem com base no harness e comandam a Zapia, com as personas Aragonê (Tutor) e Carter (Coach). O Tutor orienta, escolhe intervenções e elabora as revisões; o Coach acompanha e lembra. Não são papéis da Zapia (D-10), embora nas POCs de 04/11/2026 ela os tenha desempenhado em conversas de teste (E-10).
- **Zapia:** interface com o proprietário e executora das ferramentas, restrita ao harness e aos comandos do Tutor e do Coach (D-10).
- **Harness:** este repositório (regras, estado, validadores).
- **Revisão:** estudo guiado de um assunto com lacuna, elaborado no Gemini Notebook.
- **E0 a E4:** níveis de evidência definidos em `docs/pedagogia/MODELO_EVIDENCIAS_v1.2.md`.

## 10. Mapa de fontes

Apontar, não copiar:

- Contrato e segurança do agente: `AGENTS.md`.
- Fila e criticidade: `ROADMAP.md`. Tarefa ativa: `state/WORKFLOW.json`. Retomada: `memory/HANDOFF.md`. Resultados de estudo: `state/CURRENT.json`.
- Método, decisão, evidências, estratégia, simulados e cadernos: `docs/pedagogia/README.md` (índice).
- Persistência privada: `docs/governanca/ADR013_PERSISTENCIA_PRIVADA_DESENHO_20261107.md` e `memory/DECISIONS.md`.
- O que impede cada frente: `docs/pedagogia/MAPA_DESBLOQUEIO_FRENTES_20261107.md`.
- Edital: `edital/INDEX.md` e `docs/EDITAL.md`.
- Provas de conceito da Zapia (sintéticas): `poc/README.md`.
- Agentes, plano de estudos e pesquisa: `agents/README.md`, `docs/pedagogia/PLANO_DE_ESTUDOS_METODO_4_2_E_REVISAO_7_15_30.md` e `docs/pedagogia/ESTADO_DA_ARTE_TUTOR_COACH_20261107.md`.
- Operação, START e DELIVERY: `docs/OPERACAO.md`.
- Como escrever uma especificação e a pesquisa obrigatória: `docs/especificacoes/README.md`.
- Rotas de sessão pelos documentos de governança e persistência: `config/session_routes.json` e `scripts/session_route.py`.
- Retomada sem prompt e fila de trabalho: `scripts/next_task.py`, `scripts/record_merge_receipt.py` e `state/WORKFLOW.json`.
- Coesão entre os documentos normativos: `scripts/doc_cohesion.py` (executado no START de engenharia).
- **Substituído como porta de entrada de construção:** `docs/pedagogia/PROMPT_TRANSFERENCIA_TECNICA_v1.8.md` (histórico).

## 11. Evidências de referência

Fatos datados, não estado; resumo (texto integral arquivado, ver o fim da seção). Os itens E-01 a E-06 são **autorrelato da Zapia** (07/11/2026), em `docs/governanca/RESPOSTA_VERIFICACAO_ZAPIA_20261107.md`; nenhum agente construtor os reverificou, exceto o que consta naquele documento.

- **E-01 Mecanismo de acesso:** GitHub pela API REST e Gemini Notebook pela interface web, não há MCP de GitHub nem de Notebook (autorrelato).
- **E-02 Capacidades testadas:** GitHub (ler, criar branch, commit) e Notebook (abrir, ler fontes, enviar prompt, conferir citação) só nas POCs sintéticas; o resto não foi testado.
- **E-03 Credencial (rodada 2):** token pessoal sem expiração informada, com alcance sobre três repositórios públicos e nenhum privado; reconferir (OPEN-02).
- **E-04 Controles:** não há trava técnica de visibilidade nem de confirmação antes de escrever, só protocolo; os commits das POCs constam sob a conta do proprietário.
- **E-05 Memória e rotina:** a Zapia tem memória própria, não lê o repositório sozinha e o app é o único canal com comprovante de entrega.
- **E-06 Privacidade do Gemini:** o prompt e o contexto do notebook vão ao Google; retenção e política da conta não verificadas (OPEN-05).
- **E-07 Google Calendar e Tasks:** exclusão lógica comprovada, física não; já houve lembrete para atividade concluída e leitura ampla de Tasks.
- **E-08 Ambiente e Gemini:** sem Git, com Python; o notebook "Como estudar" é público e de terceiros; o fluxo de Notebook do Tutor não foi testado.
- **E-09 Privacidade da plataforma da Zapia:** dados em servidores nos EUA, retenção de até 36 meses; apagar o repositório privado (D-03) não elimina essas cópias.
- **E-10 Divergência de arquitetura:** nas POCs a Zapia atuou como Tutor e Coach; a arquitetura-alvo é a do D-10.
- **E-11 Pesquisa de 07/11/2026:** o Método 4.2 é público e não cita revisão em 7, 15 e 30 dias; a API oficial do NotebookLM é só Enterprise e o acesso direto por agentes é por MCP não oficial.
- **E-12 Plataformas (07/11/2026):** o TEC anuncia exportação de desempenho (CSV ou Excel), o Qconcursos só mostra em tela.

O texto integral de E-01 a E-12, com links e números, está em `docs/governanca/ARQUIVO_PRODUCT_EVIDENCIAS_E01_E12_20261118.md`.

As POCs não provam execução recorrente, acesso às plataformas de questões nem domínio pedagógico.

## 12. Pontos a confirmar

Cada ponto vira decisão ou requisito por PR; até lá, não afirmar o mecanismo. Roteiros de perguntas: `docs/governanca/PROMPT_VERIFICACAO_ZAPIA_20261107.md` (rodada 1) e `docs/governanca/PROMPT_VERIFICACAO_ZAPIA_RODADA2_20261107.md` (rodada 2). Só respostas com status `OBSERVADO` ou `DOCUMENTADO` resolvem um ponto.

- **OPEN-01:** não há trava técnica que garanta o controle P1 (visibilidade `private=true` antes de gravar) nem a confirmação antes de escrever (E-04). Até existir mecanismo técnico, por exemplo a credencial de escopo único de PR-010 e a checagem de visibilidade como passo do fluxo, **o PR-003 está bloqueado**.
- **OPEN-02:** tipo exato, expiração e redução do alcance do token que a Zapia usa hoje (E-03): hoje alcança dois repositórios do proprietário alheios a este projeto. A conferir e corrigir pelo proprietário no GitHub.
- **OPEN-03:** estabilidade e regras da automação pela interface web do Gemini Notebook, que depende de sessão, de mudanças de interface e das regras do Google (E-01, E-02).
- **OPEN-04:** credencial própria e de menor permissão para o repositório privado, ainda inexistente.
- **OPEN-05:** retenção e política de privacidade da conta do Gemini usada (E-06).
- **OPEN-06:** a eliminação **física** dos dados em Google Calendar e Tasks não está verificada; a exclusão lógica está comprovada (E-07).
- **OPEN-07:** a criação de notebook e a adição de fontes de texto pelo Tutor (D-08) não foram testadas (E-08), e "Como estudar" é público e de terceiros; falta provar o procedimento em teste sintético com fontes públicas (PR-012) e confirmar com o proprietário que "cronograma" significa o cronograma da prova no edital.
- **OPEN-09:** Tutor e Coach rodam em sessões do app Claude na nuvem (D-25); a **origem de cada comando não é provada** e a restrição da Zapia aos comandos dos agentes é só protocolo (E-04); falta provar o fluxo na prática (tarefa C5, ato do proprietário).
- **OPEN-10:** resolvido pela D-26 (Notebook só pela Zapia). Fica aberta a prova do caminho (PR-012) e a retenção do Google (OPEN-05).
- **OPEN-11:** formato real da exportação de desempenho do TEC Concursos e do Qconcursos, que não pôde ser verificado; faltam amostras reais anonimizadas (E-11, E-12). Perguntas ao proprietário: qual plano tem em cada plataforma; se o TEC mostra a exportação em Estatísticas; se o Qconcursos oferece alguma exportação, ou se a entrada será por captura ou texto colado.
- **OPEN-12:** como o agente acessa o TEC Concursos e o Qconcursos com a sessão do proprietário (navegador do proprietário, extensão ou outro) sem entregar credencial ao modelo (mesmo risco do OPEN-10); se o TEC permite leitura automatizada da própria conta (consulta ao suporte dispensada, D-22); se o Qconcursos autoriza por escrito.
