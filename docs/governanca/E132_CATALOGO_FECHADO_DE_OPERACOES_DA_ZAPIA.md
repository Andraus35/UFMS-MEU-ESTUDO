# E132 — Catálogo fechado de operações da Zapia (lote HOOK-CATALOGO), 06/12/2026

**Registro de engenharia e especificação, não contrato.** Decisão dele em 06/12/2026: "aprovo o catálogo fechado, abra o lote". Nenhum arquivo de contrato é tocado por este documento; cada arquivo de contrato (`agents/ZAPIA.md`, textos dos hooks ENG e N1X, `canal_engenharia.py`) só muda com aprovação expressa dele por arquivo, no momento.

## Problema (provado, E131)
1. O hook de Gmail disparado por e-mail **não tem** a ferramenta de atualizar outro hook; só a conversa tem. Logo o texto de um hook só muda por colagem dele.
2. O texto de um hook tem **teto de 4000 caracteres** na ferramenta da Zapia; o ENG já usa 3927. Cada operação nova (passo a passo de Notebook ou TEC) não cabe mais.
3. Resultado: toda operação nova exige colagem dele, e o ENG não cresce.

## Desenho
- **O texto do hook vira fino e fixo:** lê o pedido no `entrada` (como hoje), pega só `operacao` e `params`, busca o **procedimento** da operação num **catálogo** e executa exatamente aquele procedimento com os `params`. Colado uma vez por hook (ENG e N1X).
- **Onde mora o catálogo (decisão central):** na **`main` do repositório público** `UFMS-MEU-ESTUDO`, em `config/zapia_catalogo/<operacao>.txt`, lido por URL **raw pública** (sem credencial). Quem escreve no `entrada` (o orquestrador, direto, sem revisão) só consegue mudar **parâmetros**, nunca o procedimento. Mudar um procedimento = commit em PR + CI + **merge pedido por ele** (a aprovação humana que o contrato já exige para política e permissões).
- **Lista fechada:** o hook só executa operação cujo nome está na lista fixa do próprio texto fino e cujo arquivo existe no catálogo; fora disso escreve `PARADO OPERACAO_RECUSADA`. A lista cresce só por nova colagem dele (raro). Um arquivo novo no catálogo para um nome já listado é o caso comum e passa por PR.
- **Validação por código, antes do merge (CI):** `scripts/catalogo_zapia.py --check` recusa procedimento com: URL fora de lista (`notebook.google.com`, `tecconcursos.com.br`, `api.github.com/repos/Andraus35/ufms-meu-estudo-entrada/`), verbo proibido (apagar, compartilhar, criar hook, rotina ou lembrete, enviar por canal externo), pedido de credencial, ordem de ler corpo de e-mail, tamanho acima do teto por arquivo, não ASCII, e operação sem testes. O conjunto de nomes do catálogo é igual à lista fixa do hook (teste).
- **Ligação pedido ↔ procedimento:** o pedido leva `catalogo_sha256` calculado por código; a resposta devolve o eco (16 caracteres) do que ela leu; a conferência offline compara com o arquivo do commit de `main` correspondente. **Preventivo é o merge dele; o hash é detecção** (a Zapia não calcula hash).

## O que isto resolve e o que não resolve
- **Resolve:** operação nova ou ajuste de procedimento sem colagem e sem estourar 4000; a mudança fica em PR, com CI e merge dele.
- **Não resolve:** adicionar um **nome** de operação ao hook (colagem rara); a Zapia ter as ferramentas dentro do hook (o `eng-0032` parou no meio sem motivo; **medir antes de depender**); autenticidade (o relato dela continua autorrelato, B).
- **Risco novo e contido:** o hook passa a executar texto lido de um repositório público. A proteção é o PR com CI e merge dele; quem tiver escrita direta em `main` (hoje só o fluxo com merge) seria o ponto fraco, por isso `main` precisa de proteção de branch (ato dele, não verificado).

## Micro tarefas do lote (uma por vez, mesmo PR)
1. Esta especificação (feito neste commit).
2. `scripts/catalogo_zapia.py`: leitor, validador e gerador do hook fino; testes e contraprovas; mutantes. Sem tocar contrato. **FEITO (06/12/2026):** `--check` (CI via `tests/test_catalogo_zapia.py`), `--hook` (texto fino de ~3.700 caracteres, ASCII, lista fixa `notebook_listar`), `--selar`; etiqueta na 1a linha do procedimento (`CATALOGO <operacao> <16 hex do resto>`) que a Zapia copia do arquivo que leu (o eco `conferir_eco` compara com o commit de `main`); 24 testes e 34 mutantes mortos (`scripts/mutar_catalogo_zapia.py`, manual). Procedimento `config/zapia_catalogo/notebook_listar.txt` ja existe, **sem nome de conta no arquivo publico** (a conta Google entra no texto do hook, por `ce.CONTA_GOOGLE_NOTEBOOK`). Termos proibidos valem ate em negacao (falha fechada): o procedimento so diz o que fazer. **Limite:** o eco e autorrelato (B); a lista fixa so cresce por colagem dele; `tem_teste` confere que o nome aparece entre aspas em `tests/test_catalogo_zapia.py` (prova fraca de existencia de teste).
3. Migrar **uma** operação de baixo risco (`notebook_listar`) para o catálogo e provar com a Zapia real **num hook de teste novo**, criado por ele (colagem de criação), sem tocar o ENG nem o N1X.
4. Só se a prova passar: pedir a ele a aprovação **por arquivo** (`agents/ZAPIA.md`, textos ENG e N1X, `canal_engenharia.py`) para migrar as demais; cada migração uma colagem.

## Aprovações pendentes dele (por arquivo, no momento)
Nenhuma ainda: as micro tarefas 1 a 3 não tocam contrato. A micro tarefa 4 pedirá uma a uma.

## Resultado da micro tarefa 3 (06/12/2026): a Zapia RECUSOU criar o hook de teste (autorrelato, B)
Ele colou as 3 partes (hook CAT, procedimento lido da branch do PR #274). Ela confirmou o recebimento das 3 partes e **nao criou o hook**: recusou configurar uma automacao recorrente que executa instrucoes buscadas de um arquivo remoto do repositorio, que podem mudar depois. Alternativa que ela propos: tarefa fixa no proprio hook, limitada a `notebook_listar`, sem obedecer a instrucao remota.
**Leitura honesta:** a premissa central do desenho (procedimento remoto na `main` publica, protegido por PR + CI + merge dele) **nao e aceita pela Zapia na criacao do hook**; a protecao que eu desenhei nao muda a regra dela. Nao reescrevi o texto para esconder a busca remota (seria contornar a recusa). Consequencia: o catalogo remoto nao esta provado e, com esta recusa, nao ha como provar; o gargalo dos 4000 caracteres continua para o ENG.

## Hook de teste CAT criado e primeiro disparo (06/12/2026)
Ele aceitou a proposta dela (tarefa fixa, procedimento embutido, sem busca remota; `hook_fixo`). A Zapia criou o hook `cab218af` (recorrente, habilitado, 3.920 caracteres, primeiros e ultimos 40 conferem; autorrelato, B). `eng-0033` (`notebook_listar`, issue 117, commit `d6f9a48` no `entrada`): **o hook CAT disparou sozinho** (gatilho Gmail por assunto `CAT` funciona), mas ela usou o id `0033` em vez de `eng-0033`, nao achou o pedido e **nao fez nada** (autorrelato: "nao encontrou o arquivo de pedido"). Mesma causa do `eng-0031` (E131): faltava dizer que `<id>` e `eng-` mais os 4 digitos. **Corrigido no gerador** (`<id> = eng- plus the 4 digits (e.g. eng-0033), never the digits alone`); hook fixo agora 3.944 caracteres (teto 3.950). O `cab218af` precisa ser ATUALIZADO por ele em conversa (`catalogo_zapia.py --mensagens-criar --marcador CAT --fixo notebook_listar --atualizar cab218af`), depois novo pedido. Observado: a Zapia respondeu a pergunta (a) da conferencia com a frase do desenho anterior (`CATALOGO_AUSENTE`: NAO), nao a que a mensagem pedia: a conferencia por perguntas dela e fraca.

