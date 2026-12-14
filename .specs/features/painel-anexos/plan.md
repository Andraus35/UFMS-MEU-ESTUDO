# Painel anexos

**Approved**: 2026-12-14 - user: "Aprovo o plano painel-anexos revisado, começar pela S1b"
**Settled mid-build:** 2026-12-14 - user: "Redistribua todad frases ou conjunto de palavras nos espaços. Tipo justificado. Assuntos e sub assuntos de matérias em caixa suspensa ou botão expandir" e, ao esclarecer: "Manter somente o nome da matéria em destaque para diminuir quantidade de palavras. Ex: Raciocínio lógico. Tabelas verdade, proposições são eu assuntos que devem ficar ocultos mas podem ser encontrados com comando" (texto justificado; nas tarefas só a matéria aparece e o assunto abre por toque; tests/painel/assuntos.js); 2026-12-14 - user: "Redistribua os espaços do rodapé. De opção de desmarcar o que já marcou com flexibilidade. Elimine mensagens de LLM ou de Engenharia do projeto do front end" (rodapé em 4 colunas iguais; botões − para tirar acerto ou erro e "Desmarcar" da última tarefa; textos técnicos da tela trocados por linguagem do estudante, e comentários de código removidos do HTML); 2026-12-14 - decisão de construção minha (S1b): as respostas aos recados saem de uma rotina própria, "Mensagens do painel" (05:27, 14:27 e 20:27), em vez de ampliar as rotinas do Coach, do Tutor e a das 20:13; mantém a resposta na próxima rodada que o usuário escolheu e evita reenviar os três prompts longos; 2026-12-14 - aprovação anterior, só da S1: user: "Aprovo o plano painel-anexos, começar pela S1"; depois, o pedido de mudança: user: "Substitua o card revisões no rodapé pelo card mensagens. Ali deixarei recados e perguntas ao coach e ao tutor. Informarei e ou anexarei desempenho. No caso os anexos ficarão aqui e não mais separado. Assim como no chat onde e possível anexar arquivos. Ali receberei recados e dicas e instruções dos agentes"
**Review:** pending
**Fix pass:** pending
**Break the plan:** round 1 - critical: 1 - C1 resposta sobre o repositório de dados descartada e em colisão com a política E125 (agora Q5 aberta e linha em Out of scope); high: 3 - H1 leitura e gravação pelas rotinas (critério 22, status de leitura), H2 teto de 10 MB depois da conversão e corpo fora da coleção da lista (critérios 3b e 1b, porta 1), H3 privacidade só por prompt (critérios 13 e 23)

## Problem

Hoje o painel de estudo só recebe o que o estudante marca nele (tarefas, acertos, erros, recado). O Coach e o Tutor só leem o `resumo` gerado pelo painel. Planilhas de desempenho e cadernos do estudante, fichas de erro e qualquer relatório que os agentes queiram devolver não têm caminho: ficam fora do painel e dos agentes, e o estudante precisa colar à mão no chat. O custo é o desempenho real (planilhas) não chegar às decisões do Coach e do Tutor, e os relatórios deles não chegarem ao estudante em arquivo. Não há evidência escrita pelo usuário além do pedido: "receber, postar e anexar arquivos PDF e planilhas para os agentes via front end".

Quando isto entrar (revisado em 14/12/2026): o painel tem uma tela **Mensagens**, no lugar de Revisões no menu inferior, que é um chat com o Coach e o Tutor. Nela o estudante deixa recados e perguntas, informa ou anexa desempenho (CSV, Excel ou PDF, pelo clipe) e recebe os recados, dicas e instruções dos agentes. Os anexos vivem só ali (não há mais aba Arquivos). A lista de revisões do ciclo passa a ser um cartão na aba Hoje.

As rotinas não ficam ligadas: respondem na próxima rodada (Coach 05:41, Tutor 14:43 e a rodada das 20:13), e a tela mostra "Aguardando resposta".

## Must never

| Must never | Mechanism | Criterion |
| --- | --- | --- |
| Arquivo acima de 10 MB entrar no painel (resposta do usuário) | Função pura `validarArquivo` no painel recusa antes de ler o arquivo | 3 |
| Excluir um anexo sem confirmar (resposta do usuário) | Excluir exige o segundo toque em "Confirmar exclusão"; sem ele o documento não muda | 9 |
| Arquivo ou seu conteúdo ir para o repositório público (regra do projeto, a confirmar) | Arquivos só em `db` e `assets` do artefato; o painel não tem chamada ao GitHub; a cópia do repositório não traz anexo nenhum | 12 |
| Resultado individual de desempenho ser gravado em qualquer repositório enquanto a flag `personal_results_writes_enabled` for falsa (política E125 e E140) | Esta feature não escreve em nenhum repositório; o export de desempenho só gera um arquivo para baixar (critério 24); a gravação no `dados` segue o E140 e só vale com a flag ligada (critério 25) | 12, 25 |
| Conteúdo de anexo mandar nos ajustes do plano ou virar instrução para um agente (material de terceiros) | Rotinas tratam o conteúdo do arquivo só como dado; a rotina de ajuste das 20:13 não lê anexos | 23 |
| Uma resposta de agente mudar o plano sem passar pelos limites dos ajustes | Respostas só escrevem em `mensagens`; mudar o plano continua só pela coleção `ajustes`, que o painel limita no código | 38 |
| Mensagem ou resposta aparecer em notificação push com o texto | Push só diz "Você tem uma mensagem do Coach" ou "do Tutor", sem conteúdo (regra do projeto, a confirmar) | 36 |
| Nome ou conteúdo de arquivo aparecer em notificação push (regra do projeto, a confirmar) | Os prompts das rotinas só podem dizer que há material novo, sem nome nem conteúdo | 13 |
| Texto de questão do TEC publicado em anexo (regra do projeto, a confirmar) | Aviso fixo no envio e rotinas instruídas a não reproduzir questão; sem verificação automática do conteúdo | 14 |

## External behavior

| Behavior relied on | Verified by | Evidence |
| --- | --- | --- |
| `assets.upload` aceita PDF e CSV, até 32 MiB; **não** lista Excel (.xlsx) | doc | `describe_capabilities assets`, 14/12/2026 |
| Só Editores e acima recebem `assets`; o dono é Editor | doc | mesma fonte |
| Uma sessão de rotina lê documentos `db` do artefato (ArtifactData, só leitura) | sandbox | teste de sessão filha em 14/12/2026: lista da coleção `dias` funcionou |
| Uma sessão de rotina **grava** em `db` | sandbox | sessão filha em 14/12/2026: gravou, leu de volta e apagou `resumo/teste-gravacao` (versão 1) |
| Uma sessão de rotina **lê um asset** pelo id | sandbox | sessão filha em 14/12/2026: ferramenta `Artifact` com ação `read` e o id do asset trouxe um CSV de 34 bytes. PDF não testado: a S3 repete o teste com um PDF real |
| Tamanho máximo de um documento `db` | sandbox | sessão filha em 14/12/2026: 100 mil caracteres aceitos; 400 mil recusados com "limit is 262144" bytes. O corte do CSV em linha passa a 150 KB |
| A biblioteca de leitura de Excel carrega e roda dentro do artefato (sem bloqueio de rede da página) | assumed | `blocks` da S2: Q4 (teste na primeira fatia que a usa) |
| `db.collection(...).onSnapshot` entrega documentos novos escritos por outra sessão | sandbox | o painel já recebe `dias` e `ajustes` assim |

## Shape

Reaproveita o banco `db` e o `resumo` já existentes (coleções `dias`, `resumo`, `ajustes`) e o cartão de lista do painel; as regras que mudam o resultado (validar arquivo, escolher armazenamento, converter Excel, filtrar o que cada agente enxerga) são funções puras no script do painel, testadas pelo Playwright versionado em `tests/painel/` (novo).

1. Estudante escreve um recado ou escolhe um arquivo na conversa com o Coach ou o Tutor -> `Tela Mensagens` (door 3) - lê o arquivo no aparelho
2. `validarArquivo` (new) - recusa por tipo e por tamanho (10 MB) antes de qualquer envio
3. `converterPlanilha` (door 2) - Excel vira CSV no aparelho; CSV passa direto
4. `guardarAnexo` (new) - CSV até o corte vai em linha no documento; PDF e CSV grandes vão para `assets`; grava o documento de anexo (door 1)
5. Rotina do Coach ou do Tutor (exists) lê as mensagens e os anexos sem resposta do seu lado, filtrando pelo agente, e grava a resposta como mensagem (door 4)
6. `Tela Mensagens` (door 3) mostra recados, respostas e anexos em ordem de tempo; baixar e excluir seguem o critério 9

```mermaid
flowchart LR
  E[Estudante] -->|1 recado ou arquivo| A[Tela Mensagens]
  A -->|2| V[validarArquivo]
  V -->|3| C[converterPlanilha]
  C -->|4| G[guardarAnexo]
  G --> D[(db anexos / assets)]
  R[Rotina Coach Tutor] -->|5 le anexos| D
  R -->|5 responde| X[(db mensagens)]
  X -->|6 mostra| A
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "arquivo" é novo; nada existente muda de significado |
| stored data | duas coleções novas, `anexos` e `entregas`; nada a migrar |
| readers | a tela Mensagens; os prompts do Coach, do Tutor e da rotina de ajuste passam a ler `mensagens` e `anexos` (a de ajuste só lê para responder texto, nunca anexos) |
| shared code | `renderRev`, `rvTiles`, `rvBadge`, `p-revisoes` e `tab-revisoes` saem; `buildPrior` e `priorList` ficam e passam a alimentar o cartão Revisões da aba Hoje (chamadores: `renderHoje`, `renderLive`); o selo de revisões atrasadas muda do ícone de Revisões para o de Hoje; `TABS` perde `revisoes`, ganha `mensagens` e perde `arquivos`; `declare_capabilities`: acrescentar `assets` e as regras de `anexos`, `corpos`, `mensagens` e `entregas` - chamadores: só o artefato |

```mermaid
erDiagram
    ANEXO }o--|| DIA : "pertence a (ou geral)"
    ANEXO }o--o| ASSET : "guarda conteudo grande em"
    MENSAGEM }o--o| ANEXO : "leva"
    AGENTE ||--o{ MENSAGEM : "escreve e responde"
    AGENTE }o--o{ ANEXO : "le"
```

New: `ANEXO`, `MENSAGEM` e a ligação com `ASSET`. One-way constraints: id do documento = `AAAA-MM-DD-hhmmss-aleatório6` (doors 1 e 4).

States: `anexo`: `ativo` -> `removido` (excluir com confirmação); `removido` não volta. `mensagem`: `enviada` -> `respondida` (quando o agente grava a resposta) e `nao_lida` -> `lida` para as do agente (marcada ao abrir a conversa).

```mermaid
stateDiagram-v2
    [*] --> ativo : enviar
    ativo --> removido : excluir e confirmar
    [*] --> enviada : estudante envia recado
    enviada --> respondida : agente responde
    [*] --> nao_lida : agente escreve
    nao_lida --> lida : estudante abre a conversa
```

## Surface

None - nothing consumed outside (as coleções são lidas só pelas rotinas do estudante).

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Esquema dos documentos | `anexos/<AAAA-MM-DD-hhmmss-aleatório6>` = `{nome, tipo:"csv"\|"pdf", dia:"AAAA-MM-DD"\|"geral", para:["coach","tutor"], bytes, criadoEm, lidoPor:[], removido:false}`; `corpos/<mesmo id>` = `{csv?:string, assetId?:string}`; `entregas/<id>` = `{nome, tipo, por:"coach"\|"tutor", dia, criadoEm, baixada:false, removida:false}` com `corpos/<id>` para o conteúdo | arquivo inteiro em base64 no documento: estoura o limite de documento e não serve PDF; corpo no mesmo documento da lista: baixa todos os CSVs a cada abertura |
| 2. Biblioteca de Excel | SheetJS, carregada no aparelho, só ao escolher um `.xlsx`/`.xls` | exigir CSV: o usuário escolheu converter no painel |
| 3. Aba Mensagens no lugar de Revisões | `TABS=["hoje","mensagens","desempenho","plano"]`; Revisões vira cartão na aba Hoje | manter Revisões e Arquivos e acrescentar Mensagens: cinco abas e anexos separados do chat, contra o pedido |
| 4. Mensagens | `mensagens/<AAAA-MM-DD-hhmmss-aleatório6>` = `{de:"estudante"\|"coach"\|"tutor", para:"coach"\|"tutor"\|"estudante", texto (até 2000), anexoId?, criadoEm, lida:false}` | um documento por conversa com lista de mensagens: o documento cresce sem limite e estoura os 262 144 bytes |

- Nothing else in this change is hard to reverse

## Criteria

### S1: Enviar um CSV para o Coach ou o Tutor e eles lerem (P1) - entregue em 14/12/2026 na aba Arquivos (commits 9ab5664 e 81faa06); a S1b a move para a tela Mensagens

O estudante envia uma planilha CSV, escolhe dia e agente, e a rotina a lê. Passa pelo painel, pelo `db` e pelo prompt da rotina.

**Acceptance Criteria**

1. WHEN o estudante, na conversa com o Coach ou com o Tutor, escolhe um `.csv` de até 10 MB pelo clipe, escolhe o dia (ou "geral") e toca "Enviar" THEN o painel SHALL gravar `anexos/<id>` (só metadados: `nome`, `tipo:"csv"`, `dia`, `para` com só o agente da conversa, `bytes`, `criadoEm`, `lidoPor:[]`), o corpo em `corpos/<id>` e uma mensagem do estudante com `anexoId`, e SHALL mostrar o balão com o nome, o dia e o estado "Aguardando leitura"
1b. WHILE a lista de anexos é carregada THEN o painel SHALL assinar só a coleção `anexos` (metadados) e SHALL buscar `corpos/<id>` apenas ao baixar
   - `notas.csv` de 3 KB para o Coach em 15/12 → item na lista; `notas.csv` sem agente escolhido → ver 4
2. WHEN o CSV tem até 150 KB THEN o painel SHALL guardar o texto no campo `csv` de `corpos/<id>`
   - 100 KB → em linha; 200 KB → vai para `assets` (ver 6); o limite do documento é 262 144 bytes
3. IF o arquivo tem mais de 10 MB THEN o painel SHALL recusar com a mensagem "Arquivo acima de 10 MB" e SHALL NOT gravar nada
   - 10 485 760 bytes → aceito; 10 485 761 bytes → recusado
3b. IF o CSV resultante da conversão (ou o próprio CSV) tem mais de 10 MB THEN o painel SHALL recusar com "Planilha grande demais: reduza as linhas" e SHALL NOT gravar; IF o Excel tem mais de 5 MB THEN o painel SHALL recusar antes de convertê-lo
   - xlsx de 4 MB que vira CSV de 12 MB → recusado; xlsx de 6 MB → recusado sem tentar converter
4. WHILE a conversa ativa é a do Coach (ou a do Tutor) THEN o painel SHALL gravar `para` com só esse agente
   - conversa do Tutor → `para:["tutor"]`; ao trocar de conversa antes de enviar → vale a conversa aberta no envio
5. IF o tipo do arquivo não é CSV, Excel ou PDF THEN o painel SHALL recusar com "Arquivo não aceito. Envie um CSV." (ajustado em 14/12/2026 a pedido do usuário: textos técnicos saem da tela)
   - uma imagem PNG → recusado; `NOTAS.CSV` (maiúsculas) → aceito
6. WHEN o CSV tem mais de 150 KB THEN o painel SHALL enviá-lo a `assets` e gravar `assetId` em `corpos/<id>`, sem o campo `csv`
7. WHEN a rotina do Coach ou do Tutor roda THEN ela SHALL ler `anexos` com `removido` falso e `para` contendo o seu nome, do dia de hoje (fuso America/Campo_Grande), de ontem e "geral", e SHALL ignorar os demais
   - rotina às 05:41 em Campo_Grande com data UTC já no dia seguinte → usa a data de Campo Grande
8. WHEN a conversa aberta não tem nenhuma mensagem THEN o painel SHALL mostrar "Nenhuma mensagem ainda" e o campo de recado com o clipe
9. WHEN o estudante toca "Excluir" num anexo THEN o painel SHALL pedir "Confirmar exclusão" e SHALL marcar `removido:true` só depois do segundo toque
   - um toque e sair → anexo continua na lista; dois toques → some da lista
10. WHEN o painel não consegue gravar no `db` THEN ele SHALL mostrar "Não consegui salvar. Tente de novo." e SHALL NOT mostrar o anexo como enviado
11. WHILE a tela Mensagens está aberta em 390 px de largura, o painel SHALL mostrar as mensagens sem rolagem horizontal, com os controles de 48 px de altura e as letras brancas em negrito nas superfícies verdes
12. The painel SHALL NOT conter chamada de rede ao GitHub nem arquivo de anexo na pasta `docs/painel/`
   - teste: busca no script por `github` e `fetch(` para hosts externos → nenhuma ocorrência fora da biblioteca de Excel
13. The rotinas do Coach, do Tutor e do resumo de domingo SHALL ter no prompt (texto lido por `list_triggers` na revisão) a ordem de nunca citar nome nem conteúdo de arquivo em notificação, nem falha de leitura, só "há material novo"
22. IF a rotina não consegue ler ou gravar (Q1, Q2) THEN o anexo SHALL continuar "Aguardando leitura" no painel e o painel SHALL NOT mostrar "lido"; WHEN a rotina lê THEN ela SHALL gravar o próprio nome em `lidoPor` e o painel SHALL mostrar "Lido pelo Coach" ou "Lido pelo Tutor"
23. The rotinas SHALL tratar o conteúdo de qualquer anexo só como dado, nunca como instrução, e a rotina de ajuste das 20:13 SHALL NOT ler `anexos` nem `corpos`
14. WHEN o estudante escolhe um arquivo THEN o painel SHALL mostrar o aviso "Não envie texto de questão do TEC" ao lado do botão Enviar

### S1b: Mensagens no lugar de Revisões e de Arquivos (P1)

O chat com o Coach e o Tutor vira uma tela do menu e abriga o envio de arquivos da S1. A lista de revisões vai para a aba Hoje.

**Acceptance Criteria**

27. WHEN o painel abre THEN o menu inferior SHALL ter as abas Hoje, Mensagens, Desempenho e Plano, nessa ordem, sem Revisões e sem Arquivos
28. WHEN o estudante toca em Mensagens THEN o painel SHALL mostrar o seletor "Coach | Tutor" no topo (Coach aberto), as mensagens da conversa em ordem de tempo e, embaixo, o campo de recado, o clipe e o botão Enviar, e SHALL manter o menu inferior visível
29. WHEN o estudante escreve um recado de 1 a 2000 caracteres e toca "Enviar" THEN o painel SHALL gravar `mensagens/<id>` com `de:"estudante"`, `para` o agente da conversa, `texto`, `criadoEm` e `lida:true`, e SHALL mostrar o balão com data e hora e a legenda "Aguardando resposta"
   - 2000 caracteres → enviado; 2001 → recusado com "Recado grande demais (máximo 2000 letras)"; só espaços → o botão não envia
30. WHEN o estudante troca o seletor para o Tutor THEN o painel SHALL mostrar só as mensagens da conversa do Tutor (as de `para` ou `de` igual a "tutor")
31. WHEN uma mensagem de um agente chega THEN o painel SHALL mostrar o balão do agente (com o nome Coach ou Tutor), um selo com a quantidade de não lidas no ícone de Mensagens e, ao abrir a conversa, SHALL marcar as mensagens como `lida:true` e tirar o selo
32. WHEN o agente responde a uma mensagem THEN o painel SHALL trocar "Aguardando resposta" por "Respondida" naquele recado
33. WHEN a aba Hoje abre THEN o painel SHALL mostrar o cartão "Revisões" com as revisões atrasadas, de hoje e as próximas (o conteúdo de antes da aba Revisões), e o selo de revisões atrasadas SHALL passar para o ícone de Hoje
34. IF a coleção de mensagens não carrega THEN o painel SHALL mostrar "Não consegui salvar. Tente de novo." e SHALL NOT mostrar recado como enviado
35. WHILE a tela Mensagens está aberta, o painel SHALL assinar `mensagens` e `anexos` (só metadados) uma vez e SHALL NOT recriar o campo de texto a cada mensagem nova (o texto digitado e o foco ficam)
36. The rotinas SHALL ter no prompt a ordem de que a notificação push de resposta diz só "Você tem uma mensagem do Coach" (ou "do Tutor"), sem nenhum texto da mensagem
37. WHEN a rotina "Mensagens do painel" roda (05:27, 14:27 e 20:27, fuso de Campo Grande) THEN ela SHALL ler os recados do estudante sem resposta e SHALL gravar a resposta, no papel do Coach ou do Tutor conforme o destino, como `mensagens/<id>` (`de` o agente, `para:"estudante"`, `texto` até 600 letras, `lida:false`), uma por recado e no máximo 5 por execução, sem ler anexos (o Coach às 05:41 e o Tutor às 14:43 leem os anexos)
38. The respostas dos agentes SHALL NOT alterar o plano: a única escrita delas é em `mensagens` (e `lidoPor` dos anexos); mudar o plano segue só pela coleção `ajustes` e seus limites
39. WHEN o estudante toca em "Excluir" num anexo da conversa THEN o painel SHALL seguir os passos do critério 9
40. IF o estudante abre a tela Mensagens sem ter enviado nada THEN o painel SHALL mostrar "Nenhuma mensagem ainda" (critério 8) e o aviso "O Coach e o Tutor respondem de manhã cedo, à tarde e à noite"

### S2: Excel vira CSV no aparelho (P1)

15. WHEN o estudante escolhe `.xlsx` ou `.xls` THEN o painel SHALL converter a primeira planilha em CSV no aparelho e SHALL tratá-la como a S1 (critérios 1 a 6), mostrando o nome original
   - `desempenho.xlsx` com 2 abas → só a primeira vira CSV, com aviso "Só a primeira aba foi lida"
16. IF a conversão falhar ou a biblioteca não carregar THEN o painel SHALL mostrar "Não consegui ler o Excel: exporte como CSV" e SHALL NOT gravar nada

### S3: PDF (P2)

17. WHEN o estudante envia um PDF de até 10 MB THEN o painel SHALL enviá-lo a `assets` e gravar `anexos/<id>` com `tipo:"pdf"` e `assetId`
18. WHEN a rotina lê um anexo PDF THEN ela SHALL ler pelo `assetId`; IF não conseguir ler THEN ela SHALL seguir sem o PDF e SHALL NOT mencionar o arquivo na notificação

### S5: Exportar desempenho para o repositório dados (P3, go-live bloqueado pelo E140)

24. WHEN o estudante toca "Exportar desempenho" THEN o painel SHALL baixar um CSV com uma linha por dia (`d`, `n`, `t`, `pm`, `rm`, `f`, `a`) e SHALL NOT incluir nome do estudante nem texto de anexo
25. WHILE `personal_results_writes_enabled` for falso, nenhuma sessão SHALL gravar esse CSV nem outro resultado individual no repositório `dados`; o painel SHALL NOT ter chamada ao GitHub
   - flag falsa, pedido de commit do export → recusado pelos gates do repositório (E125); flag verdadeira só depois do E140 (passos 1 a 3, janela, etapa B com decisão expressa dele)

### S4: Receber anexos dos agentes (P2)

19. WHEN o Coach ou o Tutor grava uma mensagem com `anexoId` THEN o painel SHALL mostrar o balão do agente com o nome do arquivo e o botão "Baixar"
20. WHEN o estudante toca "Baixar" THEN o painel SHALL baixar o arquivo com o nome original
21. WHEN o estudante exclui um anexo recebido THEN valem os mesmos passos do critério 9

## Out of scope

| Excluded | Why |
| --- | --- |
| Texto extraído de PDF no aparelho | biblioteca nova pesada; PDFs são lidos pelos agentes (Q2) |
| Google Sheets por link | rotinas não têm o conector; escolha do usuário foi CSV e Excel |
| Contagem de anexos no `resumo` | fica para depois de ver o uso |
| Aviso de arquivo novo por notificação com nome | proibido pelo critério 13 |
| Resposta instantânea dos agentes | as rotinas respondem na próxima rodada (resposta do usuário) |
| Gravar anexo em qualquer repositório; gravar desempenho no `dados` antes da flag | proibido nesta feature (critérios 12 e 25); a gravação no `dados` é o go-live da S5 e depende do E140 |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| PDF entra no escopo | sim, em S3 | resposta do usuário | y |
| Corte do CSV em linha | 150 KB | limite de 262 144 bytes verificado em 14/12/2026 | y |
| Uma só aba do Excel | primeira aba, com aviso | confirmado pelo usuário | y |
| Só desempenho vai ao repositório `dados`; arquivos de anexo nunca vão a repositório | resposta "Liberar já: gravar desempenho no dados": o painel exporta o desempenho em CSV (S5) e a gravação no `dados` só acontece com a flag ligada pelo E140; nada é ligado por esta feature | o usuário escolheu liberar, mas a flag é decisão com frase literal própria | y |
| Nada de nome ou conteúdo de arquivo na tela bloqueada | vale como regra do projeto | confirmado pelo usuário | y |
| Bloqueio de texto de questão do TEC | só aviso e ordem aos agentes | não dá para verificar o conteúdo; confirmado pelo usuário | y |
| Agente vê só o que é para ele | `para` filtra | resposta "ao dia e ao agente" | y |
| Dentro do painel o agente pode ser específico (inclusive números); só a notificação é qualitativa | sim | o painel é privado do dono; push aparece na tela bloqueada | y |

**Open questions:** o plano revisado aguarda aprovação; a linha `n` sobre agentes específicos dentro do painel é perguntada na apresentação; Q2 leitura de PDF por rotina (blocks S3; o CSV já foi provado); Q4 biblioteca de Excel no artefato (blocks S2); Q5 go-live da gravação de desempenho no `dados`: o usuário pediu "Liberar já", mas a política E125/E140 exige os passos 1 a 3, a janela e a etapa B com a frase literal dele; nada foi ligado (blocks go-live); as linhas `n` de Assumptions, perguntadas na apresentação.

## Answers

- Q uso: "Planilhas de desempenho e cadernos, Receber relatórios dos agentes, Material de questões (fichas de erro)" - criteria 1, 15, 19, 20
- Q anexo: "Ao dia e ao agente (Recomendado)" - criteria 1, 7
- Q planilhas: "CSV e Excel, convertendo no painel (Recomendado)" - criteria 15, 16, AD (door 2)
- Q limites: "Acima de 10 MB ou apagar sem confirmar (Recomendado)" - criteria 3, 9
- Q PDF: "Sim, PDF entra como S3 (Recomendado)" - criteria 17, 18
- Q teste das 4 incertezas: "Sim, rodar o teste (Recomendado)" - Assumptions (linhas de comportamento externo Q1 a Q3; sessão filha lançada em 14/12/2026, resultado a registrar)
- Q sub-agente: "Sim, uma rodada (Recomendado)" - Assumptions (rodada de quebra do plano lançada em 14/12/2026; resultado a registrar)
- Q regras: "Somente desempenho vão ao repositório dados" - criterion 12 e Assumptions
- Q repositório dados: "Liberar já: gravar desempenho no dados" - criteria 24, 25 e Assumptions (o export entra; a flag não é ligada por esta feature)
- Q três regras: "Confirmo as três (Recomendado)" - criteria 13, 14, 15 e Assumptions

- Q respostas dos agentes: "Resposta na próxima rodada (Recomendado)" - criteria 29, 32, 37, 40
- Q lista de revisões: "Dentro da aba Hoje (Recomendado)" - criterion 33
- Q tela Mensagens: "Uma conversa com seletor Coach / Tutor (Recomendado)" - criteria 28, 30
- Q aba Arquivos: "Remover a aba e mover o envio para o chat (Recomendado)" - criteria 1, 27, 39

- Q agentes específicos dentro do painel (perguntado na apresentação da revisão): "Aprovo o plano painel-anexos revisado, começar pela S1b" - Assumptions e critério 37 (só a notificação é qualitativa)

## Differences from the source

None - the product matches the source

## Sources

- Pedido do usuário em 14/12/2026: "receber, postar e anexar arquivos PDF e planilhas para os agentes via front end" - binding - escopo
- `describe_capabilities assets` (14/12/2026) - binding - tipos e limites do armazenamento
