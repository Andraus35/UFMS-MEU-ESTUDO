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
