# E83: C5 e C6 do canal ponta a ponta (30/11/2026), o N1X abre `RESP eng-9NNN`

**Natureza:** entrega do item `CANAL-C5-C6`. O C5 está em `E83A_C5_RODADA_N1H.md` (rodada `n1h`, 3 de 3 conferidas, n = 1). Este documento fecha o **C6** e registra a rodada `n1i`. **Zapia e Notebook são autorrelato (confiança B), conferido por código.** Nada aqui prova a ponte Tutor → Zapia → Gemini → Coach.

## O que mudou (C6, decisão do proprietário de 29/11/2026)
- **Campainha:** `N1X <nome> eng-9NNN` (ex.: `N1X n1i-fonte eng-9001`). O id fica na faixa **reservada `eng-9000` a `eng-9999`**, para nunca colidir com os pedidos ENG e ASK (`eng-0001` em diante). Um id por comando, ligado ao nome em `comandos/engenharia/n1x/<prefixo>/ids.json` (a conferência da rodada passa a trazer `pedido_eng`).
- **Hook N1X:** ao terminar, abre `RESP eng-9NNN` (o título que a rotina de despertar E50 reconhece), em vez de `RESP <nome>`. Texto de **3933 caracteres** (teto 3950). A forma antiga da campainha (sem id) é recusada.
- **Código e testes:** `canal_n1x.py` (`campainha(nome, id)`, `extrair_pedido`, `extrair_id_resp`, `ids_da_rodada`, `mensagens_atualizar`), com contraprovas (id de ENG, fora da faixa, duplicado, `ids.json` inválido, forma antiga). Como o prompt único de atualização tinha 4756 caracteres e o chat da Zapia não aceita ~4600, gerei **3 mensagens** (`--mensagens-atualizar 6894e510`, partes remontam o texto exato).

## Atualização do hook (ato do proprietário; autorrelato B, conferido por código)
Hook `6894e510` atualizado pelo proprietário em 30/11/2026, recorrente e habilitado, filtros mantidos. Relato conferido contra o texto gerado: 3933 caracteres, primeiros e últimos 40 caracteres iguais, (a) `the command file has none` SIM, (b) `wait 10 s` SIM, (c) `plus <id>` SIM, (d) `in both files` NÃO, (e) `Execute only once` NÃO: **todos batem com o esperado**. O hook não foi lido de volta por mim (só o relato dela).

## Rodada `n1i` (kit novo, preparado uma vez; prompts do Tutor da n1h reaproveitados de propósito, para isolar a mudança do hook)
| Comando | Campainha (issue) | `RESP` aberto | Conferência por código |
|---|---|---|---|
| `n1i-fonte` | `N1X n1i-fonte eng-9001` (#60) | `RESP eng-9001` (#61), cerca de 150 s | `RECUSADA`: `SEM_CITACAO_ABERTA` (resposta sem citação) |
| `n1i-contraprova` | `N1X n1i-contraprova eng-9002` (#62) | `RESP eng-9002` (#63), cerca de 110 s | `CONFERIDA`, sem códigos finos nem de gate |
| `n1i-questao` | `N1X n1i-questao eng-9003` (#64) | `RESP eng-9003` (#65), cerca de 60 s | `PARADO`, `CONTA_ERRADA` |
Veredito do código: `N1_NAO_PROVADO` (1 conferida, 1 recusada, 1 parada). Registro no `entrada` (`03e3c07`, `comandos/engenharia/n1x/n1i/`; kit em `4d1eb4d`).

## Leitura
- **C6 (protocolo do título): os 3 comandos abriram `RESP eng-9NNN`**, 3 de 3, n = 1. O hook novo foi acordado pela campainha com id nas 3 vezes.
- **Conteúdo da rodada:** a fonte respondeu sem citação e a questão parou por `CONTA_ERRADA` (a Zapia não conseguiu selecionar a conta do Notebook). **Não investiguei a causa** (o canal ENG não tem operação "perguntar o motivo"; e a Zapia não lembra de execuções). A mesma fonte e a mesma contraprova passaram na `n1h` (3 de 3): é variação entre execuções, **n = 1, causa desconhecida**. O hook v7 diz "No citation is not an error", mas o conferidor exige citação aberta para a fonte (fica como achado, sem correção aqui: PP-05 e PP-06 tratam o volume).

## NÃO provado
- **A rotina de despertar acordar o orquestrador:** não observei nenhuma sessão nova depois dos 3 `RESP` (lista de sessões: só a minha, sem nova). Pode ser que a rotina não tenha disparado, que não gere sessão visível ou que eu não saiba vê-la; **não sei qual**.
- **A rotina conferir o N1X sozinha:** ela confere ids de ENG (`a_conferir`); a rodada N1X **não** é ENG, e a rotina não foi alterada (decisão do proprietário). Mesmo acordando, ela não confere a `n1i`; quem conferiu fui eu.
- **Estabilidade:** n = 1 por prompt (G4 exige n ≥ 20); 1 de 3 conferida mostra variação.
- A ponte Tutor → Zapia → Gemini → Coach segue sem prova de ponta a ponta.

## Próximo
`PP-14` (mascarar só o decorativo), depois PP-11, PP-17 e PP-10, um PR por vez, depois do merge do #238 e da CI da `main`.
