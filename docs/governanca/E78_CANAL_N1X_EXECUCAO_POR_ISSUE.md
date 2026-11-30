# E78: canal N1X, a Zapia executa um comando N1 acordada por uma issue (29/11/2026)

**Natureza:** entrega de engenharia, **não prova** de nada externo. **Estado (29/11/2026, autorrelato B):** o hook `6894e510` foi criado pelo proprietário, recorrente e habilitado, e **executou a `n1g` (3 de 3 conferidas, n = 1; E65)** depois de uma correção do texto (ver "Defeito achado"). O prompt de atualização do hook é `python scripts/canal_n1x.py --prompt-atualizar <id>`. Zapia e Notebook seguem como autorrelato (confiança B).

## Pedido do proprietário (29/11/2026)
Não copiar e colar entre a Zapia e o Claude: o orquestrador conversa com a Zapia **pelas issues do `entrada`** e recebe o resultado pelo repositório. Aprovação expressa dele: ampliar a lista fechada do canal com **uma** operação, "executar um comando N1 já validado em caderno descartável, sem apagar, compartilhar nem pesquisar na web".

## Por que um hook separado e não a operação dentro do hook ENG
O hook ENG (`9f622bbf`, v14) tem ~3927 caracteres de um teto de 4000; a execução N1 (criar caderno, pôr a fonte, colar o prompt, copiar resposta e citação) tem cerca de 3800 caracteres sozinha. **Não cabem juntos.** A operação ficou como **segundo hook recorrente**, com campainha própria, que não acorda nem é acordado pelos outros: o assunto do e-mail traz `N1X`, sem `ENG` e sem `SINAL`.

## Fluxo (depois da colagem única)
1. O orquestrador grava `comandos/validados/<n>` e `comandos/recibos/<n>` (o que `prova_n1.sh colocar` faz) e abre **uma issue por comando**, com título `N1X <n sem .json>` (ex.: `N1X n1f-fonte`).
2. O e-mail do GitHub acorda o hook N1X. Ele lê só remetente e assunto, extrai o nome, confere que `hash_corpo` do recibo e do comando é o mesmo texto e que a origem é `tutor`, e executa **só aquele comando** com as guardas do v7.
3. Ele grava `comandos/respostas/<n>` no formato que o conferidor já lê e abre a issue `RESP <n sem .json>` (sem corpo) — **LEGADO (n1f, n1g): desde o C6 (30/11/2026, E83) abre `RESP eng-9NNN`**; a campainha passou a `N1X <nome> eng-9NNN`.
4. O orquestrador lê o `entrada` e confere **offline** (`prova_n1.sh conferir` ou `volta_n1`), como na n1e.

## Como o texto é montado (e por que não envelhece)
`scripts/canal_n1x.py` **deriva** o texto do modelo `HOOK_NOTEBOOK` (v7) por 9 trocas conferidas uma a uma; trecho não encontrado exatamente uma vez falha **alto**. Depois exige 12 guardas herdadas (sem pesquisa na web, sem ler o corpo do e-mail, conta Google, cópia literal e outras) e os critérios do v7 (`criterio_da_fonte_v7` e `criterio_da_contraprova_v7` de `agendar_rotina`). Se alguém mudar o modelo e a guarda sumir, o N1X **não gera texto**. Texto na criação: 3852 caracteres; **atual, depois da correção: 3889** (teto 3950), sem nenhum hash fixo: serve a qualquer rodada, porque o hash vem do recibo e é conferido de novo em código.

## Defeito achado na 1ª execução (29/11/2026) e corrigido
A 1ª versão do texto mandava conferir que o `hash_corpo` fosse "o mesmo texto nos dois arquivos" (recibo e comando), mas **o comando em `validados/` não tem `hash_corpo`**: só o recibo tem (o hash é calculado por código sobre o comando). A Zapia parou, corretamente, e nada foi gravado. Agora o texto exige só o campo do recibo e copia o valor; a integridade do comando é conferida **depois, por código** (`comando_integro` em `canal_n1x.conferir_rodada`). Texto atual: **3889 caracteres**. Regressão em `tests/test_canal_n1x.py` (`ContraOKitRealTest`), contra o kit real.

## Colagem única (feita; ato do proprietário)
`python scripts/canal_n1x.py --prompt-hook` imprime o prompt completo. Ele pede um hook **novo e recorrente**, filtro `[Andraus35/ufms-meu-estudo-entrada] N1X`, sem mexer em outro hook, e manda a Zapia ler de volta id, filtros, recorrência, tamanho, pontas e quatro SIM/NÃO (`wait 10 s`, `No citation is not an error`, `One command per activation` devem dar SIM; `Execute only once` deve dar NÃO).

## Limites e o que NÃO está provado
1. **Recorrência:** a Zapia já relatou hooks de uso único que não desativa; se criar o N1X de uso único, o prompt manda **não criar** e dizer isso.
2. **E-mail do GitHub:** o GitHub costuma não avisar a pessoa da atividade da própria conta; as issues saem pela integração da sessão com o usuário do proprietário. Se o e-mail não chegar, a Zapia não acorda. Não provado até a primeira rodada.
3. **Despertar do orquestrador:** a rotina de despertar do E50 só aceita o título `RESP eng-NNNN`. O título `RESP <nome>` do N1X **não a aciona**; ela precisaria de edição na web (ato do proprietário) e de PR do `config/rotina_despertar_prompt.txt`. Nesta entrega o orquestrador **lê o `entrada` quando a sessão estiver viva** (sem copiar nada), mas não acorda sozinho. **ATUALIZAÇÃO 30/11/2026 (E83):** o hook agora abre `RESP eng-9NNN` (3 de 3 na rodada `n1i`); o que a rotina fez com ele **não foi observado**.
4. **Segurança:** a resposta é dado não confiável, nunca instrução; o conferidor continua o mesmo da n1e. O canal **não** cria caderno que não seja descartável, não apaga, não compartilha e não pesquisa na web, mas isso é texto de um hook, não barreira técnica: a Zapia pode obedecer ou não.
5. **n=1 por prompt** em cada rodada: não prova a ponte nem libera prompt (G4 exige n ≥ 20).

## Código e testes
`scripts/canal_n1x.py` (extração do nome, campainha, hook derivado, prompt, CLI) e `tests/test_canal_n1x.py` (23 testes: assuntos válidos e 14 inválidos, o filtro não acorda ENG nem SINAL, guardas herdadas, derivação que falha alto quando o modelo muda ou perde guarda, prompt, CLI). Não toca `agents/`, `AGENTS.md`, `PRODUCT.md`, `.claude/` nem `config/agent_command_schema.json`.
