# E79: canal de pergunta, o orquestrador pergunta à Zapia pelo repositório (29/11/2026)

**Natureza:** entrega de engenharia, **não prova** de nada externo. **Estado (29/11/2026, autorrelato B):** o hook `5f3b9d88` foi criado pelo proprietário, recorrente e habilitado; **o `eng-0018` foi respondido e aceito em cerca de 1 minuto**, mas com `sem registro` nos 3 itens (ver limite 1). A Zapia gravou **3565 caracteres em vez de 3604**: os 39 que faltam são exatamente ` {{credential:github_ufms_repo_token}})` (hipótese: o sistema de modelos dela consumiu o marcador); o hook funciona assim, e o texto gravado **não é o validado**. Tudo o que a Zapia responder é autorrelato (confiança B) e dado não confiável.

## Pedido do proprietário (29/11/2026)
Depois de o canal ENG responder `eng-0016` e `eng-0017` sem o motivo do `PROMPT_INVALIDO` (E65), ele pediu: "criar esse canal agora", ou seja, uma forma de perguntar o motivo de uma parada **pelo repositório**, sem copiar e colar.

## Desenho
- **Hook próprio e pequeno (ASK), não uma operação nova do hook ENG.** O texto do ENG tem 3927 de 4000 caracteres e o do N1X, 3852; não há folga. O ASK tem 3604 caracteres, é **recorrente** e tem filtro `[Andraus35/ufms-meu-estudo-entrada] ASK`. A campainha é a issue `ASK eng-NNNN`: não contém `] ENG`, `] N1X` nem `SINAL`, então não acorda os outros hooks (teste confere).
- **Pergunta de lista fechada, sem texto livre:** a única operação é `explicar_parada` com um parâmetro, `comando` (nome de um comando N1, ex.: `n1f-contraprova.json`). Um texto livre abriria canal de injeção de prompt; o `motivo` do pedido fica limitado a 300 caracteres e passa pelo filtro.
- **A Zapia responde de memória e de registros da execução anterior, sem abrir Notebook, TEC nem site.** Três itens possíveis: `passo` (o que fazia), `frase` (a frase do prompt ou a condição que julgou ser o motivo, citada literalmente) e `tela` (o que a tela mostrou). Sem lembrança ou registro, escreve exatamente `sem registro`; **nunca adivinha**.
- **Mesmo formato do E49:** `pedidos/<id>.json` (gravado pelo orquestrador, com `pedido_sha256`), `respostas/<id>.json` (só a Zapia, com o eco `pedido_sha16`), `registro/<id>.json` (orquestrador, depois de conferir) e a issue `RESP <id>` sem corpo, que a rotina de despertar (E50) reconhece. A conferência é `canal_engenharia.py --conferir <id>`: para esta operação ela usa `canal_pergunta.validar_resposta` (E49 mais no máximo 5 itens e só os rótulos `passo`, `frase` e `tela`).

## Como usar (depois da colagem única)
1. `python scripts/canal_pergunta.py --pedido eng-NNNN n1f-contraprova.json` gera o pedido; o orquestrador grava em `comandos/engenharia/pedidos/` do `entrada` e confere por leitura de volta.
2. O orquestrador abre a issue `ASK eng-NNNN`; o e-mail do GitHub acorda o hook ASK.
3. A Zapia grava `respostas/eng-NNNN.json` e abre a issue `RESP eng-NNNN`; o orquestrador confere (`--conferir`), grava `registro/` e lê os itens como dado não confiável.

## Colagem única (ato do proprietário)
`python scripts/canal_pergunta.py --mensagens` imprime as 3 mensagens (o chat da Zapia não aceita colar ~4500 caracteres de uma vez). A 3ª manda ler de volta id, conta, filtros, recorrência, tamanho, pontas e quatro SIM/NÃO: `explicar_parada`, `sem registro` e `Handle one id per activation` devem dar SIM; `Execute only once` deve dar NÃO (se der SIM, o hook é de uso único e não serve).

## Limites e o que NÃO está provado
1. **CONFIRMADO em `eng-0018`: a Zapia NÃO tem memória nem registro** da execução que parou: cada ativação de hook pode ser uma sessão separada. O texto manda dizer `sem registro`, o que seria um resultado honesto, mas inútil para o diagnóstico. **Não provado** que ela consiga explicar.
2. **Recorrência do hook** e **e-mail do GitHub** valem como nos outros canais: a atividade da própria conta pode não notificar; o ENG já funcionou assim (`eng-0016` e `eng-0017`, autorrelato).
3. **Obediência é texto, não barreira:** o hook diz para não abrir Notebook nem site; nada técnico impede.
4. **Despertar do orquestrador:** a rotina do E50 só aciona com `RESP eng-NNNN`; o ASK usa esse título, então **pode** acordar uma sessão (não provado para este hook).
5. **Contrato:** não toca `agents/`, `AGENTS.md`, `PRODUCT.md`, `.claude/` nem `config/agent_command_schema.json`; a lista fechada `OPERACOES` do ENG **não mudou**.

## Código e testes
`scripts/canal_pergunta.py` (pedido, validação do pedido e da resposta, extração do id, campainha, texto do hook, prompt, divisão em 3 mensagens, CLI), integração em `canal_engenharia.conferir` e `tests/test_canal_pergunta.py` (21 testes: pedidos inválidos e adulterados, eco e segredo, limites da operação, assunto que não acorda os outros hooks, texto do hook e exemplo que bate com o validador, divisão que remonta byte a byte, CLI e integração com `conferir` e `estado`).
