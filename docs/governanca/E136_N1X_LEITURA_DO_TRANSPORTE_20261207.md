# E136, leitura do transporte N1X de `enviar_prompt_notebook` (lote N1X-PDF, micro tarefa 1)

Somente leitura de `scripts/canal_n1x.py`, `scripts/ponte_ordem.py`, `scripts/zapia_n1_prep.py`, `scripts/command_box.py`, `scripts/volta_n1.py`, `scripts/termux/prova_n1.sh`, `config/rotina_instrucoes.json` e do clone do `entrada` (HEAD `31336f2`). Nenhum arquivo de contrato foi alterado. Sem dado pessoal. Ressalva: não li o texto do hook **implantado** na Zapia (só ela o vê); o que segue vale para o texto do repositório.

## 1. De onde vem a validação (não há `signature`)

- **Por desenho:** `scripts/command_box.py` recusa o campo `signature` (`CAMPOS_FORA_DO_ESQUEMA`); na nuvem não há assinatura que o modelo não possa forjar (S6-R7) e `origin` é só informativo. Os comandos n1 a n1v não têm `signature` por isso.
- **Validação offline, antes de existir (orquestrador):** `zapia_n1_prep.montar` passa cada comando por `notebook_prompt_validator.preparar` (forma do prompt, filtros, hash do texto) e por `command_box.validar` (nome, forma, campos, origem, operação, destino, chave/nonce/janela, params, descanso, idempotência). Só o que dá `PROMOVER` vira arquivo. O prompt vem de `config/propostas_tutor_n1.json` (autoria do Tutor, hash conferido).
- **Quem grava no `entrada`:** `prova_n1.sh colocar` (ato do proprietário, Termux) grava `comandos/validados/<nome>`, `comandos/recibos/<nome>` e `comandos/fontes/n1.txt`. O recibo é **sintético**: `codigo SINTETICO_MANUAL`, `execucao manual-n1`, `validador_sha` com 40 zeros. Não prova promoção pelo fluxo. O `promover.yml` do `entrada` está `active`, mas as execuções que li são de 18/11/2026; os comandos N1 não passam por ele.
- **O que o hook N1X confere (texto do repositório, 3935 caracteres, idêntico ao derivado por `canal_n1x.hook_n1x()`):** assunto exato `[repo] N1X <nome> eng-9NNN`; que o recibo tem um campo `hash_corpo` (o hook **não calcula nem compara hash**: "Do NOT compute any hash"); que o comando é `enviar_prompt_notebook` com `origin` exatamente `tutor`; e que não existe `comandos/respostas/<nome>` (idempotência).
- **Onde o hash é conferido:** depois, offline, em `volta_n1.processar` (`comando_integro`: `command_hash(comando) == hash_corpo` do `meta.json`) e `canal_n1x.conferir_rodada`, que também grava `fonte_sha256`.
- **Correção ao E133:** o registro de 07/12 diz "SHA-256 conferido pelo hook". Para o N1X isso **não procede** pelo texto do hook: nem o hash do comando nem o SHA-256 da fonte são conferidos pelo hook; a fonte só tem o SHA-256 calculado offline em `conferir_rodada`.

## 2. Como a Zapia recebe

Não é o comando que chega por canal: chega **uma campainha**. O orquestrador abre no `entrada` a issue `N1X <nome> eng-9NNN` (faixa eng-9000 a 9999, um id por comando, ligado em `n1x/<prefixo>/ids.json`); o e-mail de notificação do GitHub aciona o hook de Gmail recorrente da Zapia (filtros: remetente `notifications@github.com`, assunto contendo `[repo] N1X`). O hook usa só metadados do evento, busca por `curl` (só `-X`, `-H`, `-d`, sem operadores de shell) o recibo, o comando e a fonte com a credencial guardada `github_ufms_repo_token`, executa no Gemini Notebook da sessão dela, grava `comandos/respostas/<nome>` e abre a issue `RESP eng-9NNN`. `execucoes.json` registra `origem issues_do_github`. A `ponte_ordem.py` (ordem com hash e janela, filtro `ORDEM`) é um segundo caminho previsto; **não li prova de que esteja implantado** e ele herda as mesmas limitações abaixo.

## 3. O que falta para transportar uma fonte em PDF (ou texto extraído)

| # | Fato | Efeito |
|---|---|---|
| 1 | A fonte é **um arquivo fixo**: `FONTE_ARQUIVO = "n1.txt"` e `FONTE_NOME` (CF art. 37) estão **escritos no texto do hook**; a resposta precisa repetir esse `fonte_nome` (`notebook_response_check`). | Uma norma por vez só se sobrescrever `n1.txt` e o nome da fonte continuaria errado na resposta. Várias fontes exigem parametrizar arquivo e nome por comando (muda hook e `canal_n1x.py`). |
| 2 | Hook em 3935 caracteres; limite do repositório 3950 e teto da ferramenta 4000. | Sobram 15 (ou 65) caracteres; qualquer regra nova de fonte estoura. Precisa enxugar o texto. |
| 3 | O hook cola a fonte por **"Texto copiado"**. "Enviar arquivos" existe no Notebook (E47), mas o hook não o usa. | PDF exigiria upload de arquivo pela sessão da Zapia. **Não há prova** de que ela consiga. |
| 4 | O `curl` do hook só aceita `-X`, `-H`, `-d` e sem operadores de shell. | Não há como gravar um binário em disco para depois enviá-lo; PDF por este caminho é, pelo texto atual, inexequível sem outra capacidade. |
| 5 | O conferidor lê a fonte com `fonte_bytes.decode("utf-8")` (`conferir_rodada`) e confere citações contra esse texto. | Um PDF quebraria a conferência; precisa de um **texto extraído de referência** ao lado, com SHA-256 dos dois. |
| 6 | Nomes aceitos: `n1` + até 3 caracteres, papéis `fonte`, `contraprova`, `questao`; `prompt` do Tutor limitado por campo (tópico 120, lacuna 400, método 400, exigência 300, formato 300). | As normas em lote precisam de prefixos próprios e de prompts curtos. |
| 7 | Tamanho máximo de texto aceito por "Texto copiado" no Notebook e limite de fontes por caderno: **não medidos**. | Estatuto, Regimento e Código 496 podem exigir divisão em partes. |
| 8 | A norma só é conferida contra a fonte entregue. O validador confere a **forma** do prompt, não os artigos citados. | O Tutor precisa conferir os artigos antes do envio (tarefa 3). |

## 4. Alternativas para a tarefa 2 (nada foi alterado)

- **A, texto extraído (menor mudança):** o orquestrador extrai o texto do PDF oficial, grava em `comandos/fontes/<arquivo>.txt` com SHA-256 e o hook passa a receber arquivo e nome por comando. Mantém "Texto copiado", já provado em 22 rodadas. Muda `canal_n1x.py`, o modelo `HOOK_NOTEBOOK` e o hook.
- **B, PDF por "Enviar arquivos":** só depois de uma sonda pelo canal ENG que prove que a Zapia consegue baixar e enviar um arquivo; hoje o `curl` do hook não permite.
- **C, sem mudança de contrato:** uma norma por rodada, sobrescrevendo `n1.txt`, aceitando `fonte_nome` fixo errado. Não recomendo: a conferência de `fonte_nome` falharia ou perderia sentido.

Recomendação: **A**, com sonda de B em paralelo no canal ENG só se ele quiser PDF.

## 5. Decisão dele e aplicação (07/12/2026, micro tarefa 2)

Aprovados por ele, por arquivo: alternativa **A (texto extraído)**; `scripts/canal_n1x.py`; modelo `HOOK_NOTEBOOK` em `config/rotina_instrucoes.json` e `comandos/engenharia/hooks/n1x.txt` do `entrada`.

- **Aplicado em `scripts/canal_n1x.py`:** o hook deriva a fonte de `comandos/fontes/<p>.txt`, com `<p>` = nome do comando até o hífen (`n1w-fonte` lê `n1w.txt`), e o `fonte_nome` da resposta passa a ser `<p>.txt` (sem GET extra). Sai o nome fixo da CF e o hook fica só em ASCII; 3922 caracteres (limite 3950). `conferir_rodada` lê `<prefixo>.txt` e recua para `n1.txt` nas rodadas n1 a n1v. Link simbólico não é seguido.
- **Não foi preciso alterar `config/rotina_instrucoes.json`:** a troca é feita na derivação do N1X, então o modelo (e o sha256 fixado) ficam como estão e o hook de uso único continua igual. A aprovação para este arquivo não foi usada.
- **`comandos/engenharia/hooks/n1x.txt` do `entrada` não foi alterado ainda:** ele espelha o hook **implantado**, e a Zapia não atualiza hook existente a partir da execução de outro hook (E131, `eng-0032`). A atualização do hook `6894e510` é a colagem em conversa gerada por código (`python scripts/canal_n1x.py --mensagens-atualizar 6894e510`, 3 mensagens); só depois da leitura de volta da Zapia o `n1x.txt` do `entrada` é regravado. Até lá o hook implantado continua lendo `n1.txt` e `fonte_nome` da CF.
- **Convenção da fonte nova (a respeitar no preparo da tarefa 3):** o orquestrador grava `comandos/fontes/<p>.txt` (texto extraído, UTF-8), o `meta.json` da rodada leva `fonte_nome` igual a `<p>.txt`, e o SHA-256 do PDF original e do texto extraído vão no registro da rodada. Texto grande pode exigir divisão em prefixos separados (limite do "Texto copiado" não medido).
- **Testes:** `tests/test_canal_n1x.py` (56): sem `n1.txt`/CF no hook, só ASCII, falha alto se a troca não achar o trecho, fonte por prefixo vence o arquivo fixo, recuo para `n1.txt`, link simbólico.

## 6. Hook N1X atualizado e lido de volta (07/12/2026)

Por colagem em conversa, autorizada por ele como exceção (a via por hook não atualiza hook existente). Relato da Zapia (autorrelato, B): hook `6894e510`, conta e filtros mantidos, recorrente e habilitado, 3922 caracteres, pontas `This task runs every time the Gmail hook` e `or reminder. One command per activation.`, respostas (a) SIM, (b) SIM, (c) SIM, (d) NÃO, (e) NÃO, (f) SIM, exatamente as esperadas. `comandos/engenharia/hooks/n1x.txt` do `entrada` regravado com o texto derivado por código (3922 caracteres, readback pelo GitHub igual). **Limite:** só uma execução real do hook prova o efeito; a primeira rodada com fonte por prefixo (tarefa 3) é essa prova.

## 7. Primeira execução real com fonte por prefixo: falhou duas vezes (07/12/2026)

- **n1w** (`eng-9018`, issue #164 e `RESP` #165) e **n1x** (`eng-9027`, issue #166), o mesmo prompt do Estatuto com a fonte em `n1w.txt` e `n1x.txt` (SHA-256 do texto `6fc8808b…`, conferido por readback). Resposta das duas: `RESPONDIDO`, `fonte_nome: n1.txt`, sem citação; o texto diz que o caderno só tem uma nota sobre o art. 37 da CF e oferece pesquisa na web. A conferência por código recusou: `RESPOSTA_DE_OUTRA_FONTE_OU_INTERFACE` (`fonte_nome`), `G1_OFERTA_DE_WEB`, `CONTEUDO_EXTERNO_NA_RESPOSTA`, `G2_GABARITO_DECLARADO` (n1x). Veredito `N1_NAO_PROVADO`. **Nenhum conteúdo do Estatuto chegou ao Notebook.**
- **Hipótese (não provada):** o hook novo está ativo (a leitura de volta bateu), mas a Zapia leu `<p>` como `n1` (o início do nome) e abriu `comandos/fontes/n1.txt`, a nota antiga da CF, o que explica `fonte_nome n1.txt` e o caderno só com a nota. A outra explicação (texto antigo ainda em execução) não casa com o `fonte_nome`: o texto antigo exigia o nome da CF. Só uma terceira execução separa as duas.
- **Correção:** o texto passou a dar exemplo (`<p>=<name> before '-'; n1w-fonte gives n1w, not n1`), 3944 caracteres; o limite agora é conferido **depois** das guardas, para não mascarar guarda perdida. Isto exige nova colagem de atualização (mensagens em `scratchpad`, geradas por `canal_n1x.py --mensagens-atualizar 6894e510`); o `n1x.txt` do `entrada` só é regravado depois da leitura de volta.
- **Não enviados:** `n1y` (Regimento) e `n1z` (Código 496), para não repetir a falha. Os kits estão preparados.

## 8. Hook corrigido e provado em parte; a colagem da fonte no Notebook ainda falha (07/12/2026)

Hook com o exemplo de `<p>` atualizado por colagem em conversa (leitura de volta: 3944 caracteres, pontas e SIM/NÃO como esperado) e `n1x.txt` do `entrada` regravado (readback igual). Quatro execuções reais depois:

| Rodada | Fonte (caracteres) | Resultado |
|---|---|---|
| n1w, n1x (antes da correção) | 38573 | `RESPONDIDO` com `fonte_nome n1.txt` e caderno só com a nota da CF: `<p>` lido como `n1` |
| n1aa (`eng-9030`, #168) | 38573 | `PARADO FONTE_CONTEUDO_INDISPONIVEL`; `fonte_nome n1aa.txt`: **o `<p>` agora está certo** |
| n1ab (`eng-9033`, #170) | 5172 | `PARADO SOURCE_TEXT_UNAVAILABLE` |
| n1ac (`eng-9036`, #172) | 1911 | `PARADO INSERTAR_BLOQUEADO` (chegou ao passo do "Inserir" e o botão não aceitou) |

- **Provado:** o hook novo está ativo e resolve `fonte_nome` e o nome do arquivo da fonte por prefixo. As três paradas são códigos que o texto do hook **não define** (a Zapia os nomeou); nenhum trecho de norma chegou ao Notebook.
- **Não provado, causa desconhecida:** quanto vale tamanho (a fonte de 251 caracteres funcionou em 22 rodadas; 1911 já falhou, mas por motivo diferente do de 5172) e quanto vale a instabilidade da interface. Não tenho como ler o que a Zapia viu; só o relato dela. Quatro rodadas não bastam para separar as hipóteses.
- **Não repito rodadas às cegas.** Alternativas ainda não testadas (cada uma exige decisão dele, e algumas, mudança de contrato): fonte por **Drive** (o Notebook oferece "Drive"; o arquivo teria de estar acessível à conta do Notebook), fonte por **"Sites"** (URL do Boletim; não sei se o Notebook aceita PDF por URL), ou **fonte em partes mínimas** (trechos de até cerca de 250 caracteres, o único tamanho provado).
- **Limite:** `n1y` (Regimento) e `n1z` (Código 496) seguem preparados e **não enviados**.

## 9. Causa encontrada: quebras de linha na fonte (07/12/2026)

- **Diagnóstico direto não existe:** o ASK `eng-0061` (explicar a parada da `n1ac`) voltou `sem registro` nos três itens (a Zapia não guarda memória das execuções) e a listagem `eng-0062` mostrou o caderno mais recente como "Notebook sem título, 0 fonte". Ambos `ACEITA` por código, registrados em `registro/`.
- **Hipótese testada:** a única fonte que o Notebook aceitou em 22 rodadas (251 caracteres) era **uma linha só**; as que pararam têm quebras de linha. `n1ad` (`eng-9039`, issue #178) repete o texto da `n1ac` (1992 caracteres, Título I, Cap. I do Estatuto) **em linha única** (`n1x_normas_prep.py --linha-unica`; só espaços mudam, nenhuma palavra).
- **Resultado:** `RESPONDIDO`, `fonte_nome n1ad.txt`, 11419 caracteres de resposta e uma citação que reproduz o início da fonte. Conferi à mão o quadro contra o texto-fonte (Art. 1º e §§ 1º a 4º, Art. 2º, incisos I a VI): **fiel**. O mesmo texto com quebras de linha (`n1ac`) parou em `INSERTAR_BLOQUEADO`. **Causa do transporte: quebras de linha (hipótese confirmada nesta amostra, n = 1 por braço, sem repetição).**
- **Efeito do tamanho (n1aa, n1ab):** não testado em linha única; as paradas daqueles dois podem ser as mesmas quebras. Próxima sonda: Título I inteiro (5 mil) e depois a norma inteira, em linha única.
- **O que ainda recusa por código (`N1_NAO_PROVADO`):** o conferidor foi desenhado para respostas curtas de uma pergunta: `MAX_TEXTO 6000` e `MAX_CITACAO 400` (aqui 11419 e 781), `G1_NUM_PERGUNTAS`, `G1_LONGO_DEMAIS`, `G2_GABARITO_DECLARADO`, `G1_OFERTA_DE_WEB`. Os prompts da LG7 pedem quadro, 10 perguntas e gabarito, então **colidem com esses gates**. Não alterei `notebook_response_check.py` nem `notebook_gates.py` (contrato, sem aprovação). Escolha dele: (a) reformular os prompts da LG7 para uma pergunta de recuperação por rodada, como o formato já provado; ou (b) aprovar limites e gates próprios para quadro de norma.

## 10. Respostas dele no fim da rodada e protocolo do hook N1X (07/12/2026)

**Respostas (também em `memory/PERGUNTAS.json`):** (1) LG7: **reformular os prompts**, uma pergunta de recuperação por rodada, sem tocar `notebook_response_check.py` nem `notebook_gates.py`; antes, sondar a norma inteira em linha única (tamanho). (2) Pendências a tratar depois da LG7: estruturas TEC pelo canal (guia 108839643 e folhas do 523 além das 45), catalogação do edital de 118 páginas e das publicações 174 e 176 com `retificacoes_verificadas`, e medição de custo e prazo das mensagens da Zapia ao estudante (S19, S20; só desenho, nada enviado). (3) Ordem: LG7 primeiro, Estatuto, Regimento e Código 496, uma norma por vez, no mesmo lote do #288. (4) Documentar o protocolo abaixo.

**Protocolo para mudar o texto do hook N1X** (`6894e510`; só se muda por colagem dele, e hoje já foi duas vezes):
1. **Motivo medido.** Só se muda com uma rodada real que falhou por causa do texto (código de parada ou `fonte_nome` errado), nunca por hipótese.
2. **Texto por código.** `python scripts/canal_n1x.py --mensagens-atualizar 6894e510`; tamanho abaixo de 3950 caracteres e guardas conferidas (o limite é checado depois das guardas).
3. **Leitura de volta** da Zapia: ID, filtros, recorrente, habilitado, tamanho e pontas, mais as respostas SIM/NÃO (a leitura é autorrelato, B).
4. **Sonda de uma rodada** com fonte pequena e o código de resposta esperado; só depois regravar `comandos/engenharia/hooks/n1x.txt` do `entrada` e anotar aqui. A leitura de volta nunca prova o efeito (n1w e n1x leram `<p>` como `n1` com a leitura de volta correta).
5. **Fonte em linha única** (`--linha-unica`): quebras de linha impedem a colagem no Notebook. Prompt aceito pelo validador só prova forma; os artigos citados o Tutor confere antes do envio.

## 11. Prompts da LG7 reformulados e novas sondas (07/12/2026)

- **Prompts novos (uma pergunta por rodada):** `n1ae` Estatuto (art. 2º: seis instrumentos), `n1y` Regimento (art. 2º, VIII e IX: Código de Ética e Regulamento Disciplinar do Estudante), `n1z` Código 496 (art. 3º, II: seis princípios e valores). Método, exigência e formato são **idênticos** ao modelo do Tutor (`config/propostas_tutor_pte12.json`, `n1-fonte.json`, provado em rodadas anteriores); só tópico e lacuna são do orquestrador, com autoria declarada `orquestrador_sobre_modelo_do_tutor` e conferência byte a byte em `n1x_normas_prep.carregar`. Âncoras conferidas no texto dos PDFs oficiais. Estatuto art. 2º I a VI; Regimento art. 2º VIII e IX; Código art. 3º II.
- **Sondas, todas `PARADO`, nenhum trecho chegou ao Notebook:** `n1ae` (38412 bytes, linha única): `SOURCE_TEXT_UNAVAILABLE`; `n1af` (2016 bytes, linha única): `SOURCE_TEXT_UNAVAILABLE`; `n1ag` (1894 bytes, linha única): `GITHUB_SOURCE_PAGE_404`. A `n1ad` (1992 bytes) tinha passado. O mesmo passo (ler a fonte) deu quatro códigos diferentes em seis rodadas, então o tamanho sozinho não explica; **a leitura da fonte é instável**.
- **Hipótese nova, a mais barata de testar:** o `GET .../contents/` devolve a fonte em **base64** e a Zapia precisa decodificá-la sem ferramenta; 251 bytes ela decodifica, 2 mil a 38 mil não de forma estável. Correção: pedir o **texto cru** (`Accept: application/vnd.github.raw`) só no GET da fonte. O texto do hook passou a 3948 caracteres (saiu a lista de pastas, redundante com os URLs literais) e exige a 3ª colagem de atualização (protocolo da seção 10: motivo medido, leitura de volta, sonda de uma rodada, só então regravar `n1x.txt`).
- **Fora do escopo:** o plano v2.1 segue rascunho; ele informou a data de início real como hoje, 07/12/2026, e o plano só vira oficial depois do primeiro dia.

## 12. Resolvido: a fonte tem de ser um dispositivo curto (07/12/2026)

- **Hook de 3948 caracteres** (leitura crua da fonte) atualizado por colagem e lido de volta; `n1x.txt` do `entrada` regravado (readback igual).
- **Norma inteira ainda para:** `n1ah` (Estatuto, 38412 bytes, texto cru) `PARADO SOURCE_TEXT_UNAVAILABLE`. Já com trecho pequeno a cadeia anda: `n1ai` (arts. 1 e 2, 1894 bytes) leu a fonte e respondeu; o conferidor recusou por `CITACAO_LONGA_DEMAIS` (a regra conta `;` e `:` como fim de frase, então enumerações de incisos sempre estouram).
- **O que o conferidor exige da fonte, e por isso da pergunta:** citação com no máximo 2 "frases" (`.`, `;`, `:`, `!`, `?`) e no máximo 400 caracteres (`MAX_CITACAO`), resposta até 6000; a citação do Notebook é o **trecho inteiro** da fonte. Logo a fonte de cada rodada é **um dispositivo, até cerca de 400 caracteres, sem `;` nem `:`**, como a de 251 caracteres que funciona desde a n1; sem cabeçalho de norma na fonte (a norma vai no tópico do prompt). `n1aj` (1505 bytes com cabeçalho): citação de 612 caracteres, `TEXTO_VAZIO_OU_GRANDE_DEMAIS`.
- **LG7 conferida pelo N1X (`PRONTO_PARA_O_TUTOR`, citação idêntica ao texto-fonte):** `n1ak` Estatuto art. 1º, § 2º (três tipos de Unidades); `n1y` Regimento art. 8º (elaborar, aprovar, implementar, coordenar e avaliar); `n1am` Código 496 art. 8º (Termo de Posse; declaração obrigatória na redistribuição), com o código fino `CONTEUDO_EXTERNO_NA_RESPOSTA` (aviso, não recusa). A `n1z` e a `n1al` (Código, art. 6º) voltaram sem citação aberta (`SEM_CITACAO_ABERTA`); a `n1y` trouxe erros de grafia na pergunta ("Agêncios", "attuação"): **a resposta do Notebook é dado não confiável** e o Tutor confere antes de qualquer uso.
- **Limites:** n = 1 por dispositivo; sem prova de que a Zapia leia de forma estável (taxa de falha da fonte em rodadas anteriores: 3 de 6). A norma inteira no Notebook continua inviável por este caminho; estudo de norma exige uma rodada por dispositivo ou outra via de fonte (decisão dele).
- **Âncoras conferidas contra os PDFs oficiais:** Estatuto art. 1º § 2º; Regimento art. 8º; Código arts. 6º e 8º.

## 13. Fila por dispositivo (`scripts/n1x_fila.py`) e primeiro lote medido (07/12/2026)

- **Decisão dele:** seguir com a rodada por dispositivo, sem via Drive, e implementar a fila (listar candidatos, rodar um por vez, repetir com prefixo e id novos, medir). Entra no mesmo PR (#288) porque é a mesma micro tarefa 3 (enviar os prompts das normas) e reaproveita `n1x_normas_prep.py`.
- **O que a fila faz:** `--listar` mostra só os dispositivos que cabem no formato (até 380 caracteres, no máximo 2 "frases" pela contagem do conferidor, sem `;` nem `:`, sem revogados, só o anexo da norma); `--rodar` (com `--efetivar`) monta o prompt (método, exigência e formato idênticos ao modelo do Tutor), publica no `entrada` com leitura de volta, abre a campainha, espera e confere por código; falha repete até 2 tentativas, sem resposta não repete. Candidatos achados: Estatuto 23, Regimento 20, Código 33. "Art. 10." e seguintes sem ordinal nunca passam na citação (3 fins de frase) e ficam fora.
- **Primeiro lote (2 por norma, escolha de amostra, não por cobrança):** 6 de 6 `PRONTO_PARA_O_TUTOR` na primeira tentativa (`n1an` a `n1as`): Estatuto art. 1º § 3º e art. 3º; Regimento art. 12 § 1º e art. 18 § 1º; Código art. 7º e art. 22 § 1º. Em todas a citação é idêntica à fonte. Aviso fino `CONTEUDO_EXTERNO_NA_RESPOSTA` na `n1ar`.
- **Taxa:** 6 de 6 neste lote; somada às 3 fontes curtas anteriores desta sessão (`n1ak`, `n1y`, `n1am` conferidas; `n1z` e `n1al` sem citação) fica 9 de 11 rodadas curtas conferidas. **n pequeno, sem intervalo de confiança; não é prova de estabilidade.**
- **Limites:** a escolha dos dispositivos mais cobrados é do Tutor ou dele; sem `termos_secretos` o filtro de gabarito revelado fica fraco; a pergunta é formulada pelo Notebook e às vezes tem mais de uma parte; a resposta é dado não confiável e o Tutor a revisa antes de usar com o estudante.

## 14. Segundo lote da fila: top 5 do Tutor (08/12/2026)

- **Pedido dele:** "Corrigir as 6 perguntas do Tutor" e rodar o top 5 do Tutor de cada norma pela fila (16 dispositivos: os 15 do ranking revisado e a repetição do Art. 8º do Regimento, a `n1y` rejeitada).
- **Resultado:** **15 de 16 dispositivos conferidos** (`PRONTO_PARA_O_TUTOR`, citação igual à fonte) em **20 rodadas, 15 com sucesso (75%)**. Estatuto 5 de 5 (6 rodadas); Regimento 5 de 6 (8 rodadas); Código 496 5 de 5 (6 rodadas). Falhas por rodada: paradas registradas (`PARADA_REGISTRADA`, 4) e `SEM_CITACAO_ABERTA` (1). **Art. 12 § 3º do Regimento falhou nas 2 tentativas** (`n1be`, `n1bf`), sem causa registrada (o hook não grava o código no relatório da fila neste caso); fica pendente.
- **Somando todas as rodadas curtas desta sessão desde a correção da fonte** (6 de 6 do primeiro lote + este): 21 de 26 rodadas conferidas (81%). n pequeno, sem prova de estabilidade.
- **O que a fila não corrige:** a pergunta é formulada pelo Notebook, e ele **ignora o "UMA pergunta"** do modelo: 11 das 15 perguntas conferidas têm duas ou três partes (regra, autoridade, exceção etc.), e alguns resíduos "[1]" ficam na frase. O Tutor já havia apontado isso. A citação é sempre a da fonte, então o conteúdo é confiável; a **forma da pergunta é o ponto fraco**.
- **Recomendação (para decisão dele):** deixar o **Tutor** redigir a pergunta de recuperação ativa a partir do dispositivo conferido (uma parte só) e usar o Notebook como **prova de fundamentação** (resposta e citação iguais à fonte), não como autor da pergunta. Exige só mudança de procedimento e do relatório da fila, sem tocar contrato.
- **Limite:** a resposta do Notebook segue dado não confiável; nenhuma pergunta vai ao estudante sem revisão do Tutor.
