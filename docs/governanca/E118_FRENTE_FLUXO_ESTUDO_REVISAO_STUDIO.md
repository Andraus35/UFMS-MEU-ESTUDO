# E118 — Frente B9: fluxo de estudo (TEC) e revisão (Gemini Studio) com medição dos formatos, 02/12/2026

**Estado: PROPOSTA PERSISTIDA, NADA APROVADO.** Registro de engenharia, não contrato. Pedido do proprietário em 02/12/2026 (mensagem sobre fases, Studio, medição, mensagens e botões); ele pediu (a) uma proposta antes de qualquer alteração e (b) persistir a frente com **prioridade** e com **validação obrigatória entre lotes**, garantida por código (`scripts/lote_validacao_gate.py`, ver abaixo). Nenhum arquivo de contrato (`PRODUCT.md`, `agents/`, `config/agent_command_schema.json`, `config/rotina_instrucoes.json`, operações do canal) foi tocado. Autorrelato da Zapia (B) vale para tudo o que vem dela.

## Requisitos do proprietário (resumo fiel)
1. **Fases, não alternativas:** estudo no **TEC Concursos**, revisão no **Gemini Notebook**. A fase define a ferramenta; o Tutor não escolhe entre as duas.
2. Na revisão o Tutor usa **só os recursos da aba Studio** (nunca o chat comum para conduzir a revisão). Escolhe o tipo e o formato a partir do conteúdo estudado e dos resultados do TEC (resoluções e relatórios que ele trouxer), sem inventar resultado nem deduzir desempenho sem evidência; diz o que falta.
3. **Testar e medir** quais formatos funcionam melhor para ele, sem concluir por uma tentativa nem pela preferência declarada.
4. Mensagens da rotina **só no app Zapia** (nunca WhatsApp, Telegram, e-mail ou outro). Estudo: botão ou link **"Estudar questões"** para `https://www.tecconcursos.com.br/`. Revisão: **"Fazer revisão"** para `https://notebook.google.com/`. Não prometer botão nem deep link do Studio sem verificação.
5. A mensagem diz se é estudo ou revisão; na revisão separa **fato registrado** de **interpretação pedagógica**; sem evidência, o formato é hipótese a testar.

## O que conflita com o que existe hoje
- O desenho atual leva o Tutor ao Notebook pelo **chat** (`enviar_prompt_notebook`); o requisito é Studio. A amostra N1/G4 (n = 10; contraprova 4, fonte 2 do prompt novo, questão 4) mede o **chat**: deixa de servir à revisão e fica só como teste técnico da ponte (decisão dele pendente).
- O canal de engenharia (lista fechada em `canal_engenharia.OPERACOES`) **não tem operação do Studio**; as duas necessárias (`notebook_studio_gerar`, `notebook_studio_relatar`) mudam o contrato do canal.
- A saída do Tutor/Coach é um resumo de 120 caracteres; "fato × interpretação" exige esquema maior (PTE-10, decisão dele pendente).
- `CURRENT.json` está em E0 com zero resultados: a 1ª escolha de formato é hipótese.
- Resultados individuais **não podem ser gravados** no repositório (nem no privado) pela política atual: a medição precisa de decisão dele sobre onde guardá-los.

## Fluxo proposto
- **Fase por código:** estudo se há caderno pendente (`pending_cadernos` no `CURRENT.json`); revisão se há revisão vencida (`pending_reviews`, padrão 7, 15 e 30 dias, D-11) ou erro recorrente que o Tutor justifique.
- **Formatos vistos na tela dele (02/12/2026, celular):** Resumo em Áudio, Apresentação, Resumo em Vídeo, Mapa mental, Relatório, Cartões didáticos, Teste e Infográfico. A "Tabela de dados" citada pelo Google **não** apareceu; a lista final vem da Zapia. O Studio só gera depois de haver fontes no notebook.
- **Fontes do Studio:** texto oficial (lei, edital) e notas do Tutor; **nunca** texto de questão nem comentário do TEC (o repositório já filtra texto de questão).
- **Escolha do formato:** tabela fixa evidência → formato (erro recorrente, assunto frágil, falha de recuperação, conceito a consolidar), com justificativa por linha; dado insuficiente → "hipótese a testar".

## Dados do TEC via Zapia
- Previsto no contrato atual (`CONTRATO_ENTREGA_DESEMPENHO_TEC_20261118`): por assunto, código, profundidade, título, questões, acertos, erros e peso; recorte; pontuação declarada; `gerado_em`; totais; procedimento (autorrelato). Estrutura de cadernos por `tec_listar_cadernos` e `tec_estrutura_caderno`.
- **Pode faltar:** resolução por questão, tipo de erro e tempo por questão (o contrato não prevê; não se sabe se o TEC exporta). A exportação manual pela Zapia (ato dele pendente) responde.

## Medição dos formatos
- Rodízio de formatos entre tópicos de dificuldade parecida; medida principal = **teste de recuperação no TEC** (questões novas do mesmo tópico) em 7, 15 e 30 dias. O "Teste" e os cartões do Studio **não** são a medida principal (a ferramenta avaliaria o próprio formato).
- Registrar por tentativa: formato, tópico, nível de partida, tempo e tentativas (relato dele), e o que não foi medido. Medido separado de hipótese.
- Mínimos para qualquer afirmação ("observações pareadas por formato", "verificações"): **proponho e ele aprova**; nenhum número inventado aqui.
- **Limite grave:** a prova objetiva é em 17/01/2027 (46 dias em 02/12/2026): cabe no máximo um ciclo de 30 dias com poucos tópicos por formato. O resultado será **indicativo**, não prova. Confundidores difíceis de controlar: tópico, exposição prévia, tempo de estudo, efeito do próprio teste.

## Mensagens e botões
- **Botão:** nenhuma evidência (repositório e web) de que rotinas da Zapia entreguem botões; só texto, lembretes e agendamento. Alternativa nativa: mensagem no app com **link clicável**. Teste proposto: uma mensagem sintética única com link simples e link com rótulo; ele relata o que apareceu.
- **Deep link do Studio:** não verificado; a documentação do Google só descreve links de compartilhamento por item (exigem notebook compartilhado; o canal proíbe compartilhar). Sobra o link do notebook de revisão, com teste de onde abre.
- **Só app:** o texto do hook recorrente do PTE-05 já manda avisar só no app (E117); os hooks N1X já colados ainda dizem "notification" e exigem nova colagem dele. O diagnóstico do E117 mostrou a última notificação por WhatsApp (autorrelato).
- O texto da mensagem sai de **campos fechados** renderizados por código; depende do PTE-10.

## Máxima do proprietário (02/12/2026): cognição livre, entrega por gate determinístico, na construção E PRINCIPALMENTE na execução real
O LLM é livre para raciocinar, propor e escolher (probabilístico). **Nada do que ele produz tem efeito sem passar por um gate determinístico, e isso vale a cada execução real, não só nos testes da CI.** Em cada saída probabilística do fluxo: entrada fechada, saída de esquema fechado, validador em código, **falha fechada** (sem PASS não há mensagem, pedido ao Studio, gravação nem conclusão) e recibo do que o gate decidiu. Fica no plano como matriz `saidas_probabilisticas` do bloco B9 (`state/BLOCOS.json`); o gate de lotes reprova um lote que produz saída sem gate de execução na matriz, e **só aceita o lote como validado se o script do gate de execução existe**.
| Saída do LLM (produtor) | Lote | Gate de execução (código, falha fechada) |
|---|---|---|
| S1 Formato do Studio e justificativa (Tutor) | FLX-B | formato dentro da lista verificada; a evidência citada existe nos dados ingeridos, ou a escolha é marcada "hipótese a testar" |
| S2 Campos da mensagem: fase, fato registrado, interpretação (Tutor, Coach) | FLX-B | mensagem renderizada por código de campos fechados; link só da lista permitida; canal só app; fase igual à calculada por código; fato só de dado que existe |
| S3 Análise do experimento (proposta do Tutor) | FLX-B | a conclusão sobre formato é calculada por código com regra de n mínimo aprovada por ele; o LLM não calcula nem conclui |
| S4 Item gerado no Studio (relato da Zapia, autorrelato) | FLX-C | relato de volta conferido por código (tipo, título, hora, existência) antes de qualquer mensagem "revisão pronta"; sem relato conferido, nada é afirmado |
| S5 Exportação de desempenho do TEC (relato da Zapia) | FLX-D | conversor recalcula totais e recusa dado fora do contrato; sem PASS nada entra no plano |
Já existem em execução e continuam valendo: `validar_saida` e `rodada` (Tutor e Coach), `canal_engenharia.montar_pedido`, `notebook_response_check.conferir`, o decisor da amostra e a guarda de leitura das plataformas. **Os scripts de S1 a S4 ainda não existem** (nome reservado no plano); só S5 tem o script hoje. **FLX-A** produz a especificação completa dessa matriz (sem lacuna) antes de qualquer código.

## Lotes (um por vez; validação obrigatória entre lotes)
Plano no bloco `B9-FLUXO-ESTUDO-REVISAO` de `state/BLOCOS.json`, **ordem 1** por decisão dele de 02/12/2026. A ordem é uma cadeia: FLX-A, FLX-B, FLX-C, FLX-D.
| Lote | Conteúdo | Só começa com |
|---|---|---|
| **FLX-A** | Especificação e decisões: decisões dele registradas, especificação do fluxo e da medição, itens de tratamento. **Só texto.** Mudar `PRODUCT.md` ou `agents/` exige aprovação expressa. | #255 mesclado e as decisões 1 a 6 abaixo |
| **FLX-B** | Código offline com dados sintéticos: seletor de fase, tabela evidência → formato, renderizador da mensagem, desenho e análise do experimento, com contraprovas e mutantes. | FLX-A **validado** e PTE-10 decidido |
| **FLX-C** | Canal do Studio: duas operações novas (contrato), um teste real de gerar um item, teste da mensagem com link no app. | FLX-B **validado** e aprovação das operações |
| **FLX-D** | Ingestão e guarda dos resultados (exportação do TEC pela Zapia), execução do experimento. | FLX-C **validado**, política de dados decidida e exportação feita |

## Garantia determinística (feita neste lote de persistência)
`scripts/lote_validacao_gate.py` (checado em `tests/test_lote_validacao_gate.py`, que roda na CI): num bloco marcado `validacao_entre_lotes` (hoje só o B9) um lote **só pode estar `em_andamento` ou `validado` se todos os anteriores estiverem `validado`**; `validado` exige o arquivo de validação do lote, o recibo (PR, head de 40 hex, CI `success`) e a lista de testes; só um lote `em_andamento` por vez; cada lote depende do anterior; e o `scope` do `state/WORKFLOW.json` que cita um lote do B9 precisa nomear o lote `em_andamento` (não outro). **Limites:** o gate prova ordem, presença e forma dos registros; **não** prova que a CI do recibo foi verde (isso é do `single_flow_gate --remote`) nem que a validação é boa; quem edita o JSON à mão para marcar `validado` sem arquivo ou recibo é barrado, mas um recibo falso bem formado só a revisão humana e a CI remota pegam. O merge continua só por pedido dele.

## Decisões dele pendentes (resposta pergunta a pergunta)
1. Aprovar o rumo e a ordem dos lotes. 2. Onde guardar os resultados individuais para medir (política atual não permite nem no privado). 3. Aprovar as duas operações novas do Studio. 4. Autorizar a mensagem de teste com link no app. 5. Aprovar o PTE-10 e decidir a colagem do hook só-app. 6. Destino da amostra do chat (n = 10, G4): vira teste técnico da ponte.

## Fontes consultadas (pesquisa de 02/12/2026, sem dado pessoal)
Google (Studio, atualizações de 2025 e de março de 2026, link por item da apresentação) e imprensa sobre a Zapia: `https://blog.google/innovation-and-ai/models-and-research/google-labs/notebooklm-video-overviews-studio-upgrades/`, `https://workspaceupdates.googleblog.com/2026/03/new-ways-to-customize-and-interact-with-your-content-in-NotebookLM.html`, `https://support.google.com/notebooklm/answer/16757456`, `https://www.mobiletime.com.br/noticias/03/06/2025/zapia-conecta-whatsapp/`. Nada disso confirma botões na Zapia nem deep link do Studio.
