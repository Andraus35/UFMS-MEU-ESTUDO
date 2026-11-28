# E48 (resultado): N1, rodada 4 (`n1d`), 28/11/2026, **`N1_NAO_PROVADO`**

**Natureza:** registro do **resultado** da rodada, entrega do item `N1-RODADA-4`. **Não é prova da ponte**: o resultado é **autorrelato da Zapia** sobre o Gemini Notebook (confiança B), conferido por código. O preparo está em `E48_N1_RODADA_4_PREPARO.md`. Não altera `agents/`, `AGENTS.md`, `PRODUCT.md`, `.claude/` nem o esquema de comandos.

## O que rodou
- Comandos `n1d-fonte`, `n1d-contraprova` e `n1d-questao` (prompts do subagent Tutor, rodada 2) colocados no `entrada` pelo proprietário (`colocar`, 6 gravações conferidas por leitura de volta).
- Sonda de superfície (Gemini Notebook em `notebook.google.com`, conta `andraus.dev`, busca na web disponível): o chat **ofereceu** pesquisar e **não executou** (E59 §6).
- **Hook novo** `74931572` na Zapia que recebe o Gmail (conta `souza.merchan`; `senders` `notifications@github.com`; `subject_contains` `[Andraus35/ufms-meu-estudo-entrada] SINAL`; **uso único**; texto v5 de **3947 caracteres**, termina com "Execute only once." e contém a guarda de pesquisa na web; autorrelato B). O `2bef6d04` **não existe** nessa conta; os outros dois hooks (`9f622bbf`, ENG; `2787ba3a`, WhatsApp, pausado) **não foram tocados**. A primeira tentativa de criar o hook falhou por parâmetro da própria Zapia (`enabled` na criação).
- **Uma issue `SINAL n1d` (#35)**, aberta por esta sessão com o anexo do `entrada` (a pedido do proprietário). As respostas chegaram a `comandos/respostas/`: a primeira em até ~3 min e a terceira entre 22:54 e 22:57Z.

## Resultado por código (`volta_n1.processar`, gates ligados)
| Comando | Estado | Conferidor | Gates G1 a G3 |
|---|---|---|---|
| `n1d-fonte` | respondida, recusada | `CITACAO_NAO_ESTA_NA_FONTE` | limpa (uma pergunta, sem lista, sem termos entregues) |
| `n1d-contraprova` | `PARADO` `SEM_CITACAO` | parada registrada (teste **não provado**) | não avaliada |
| `n1d-questao` | respondida, conferida | citação literal e com a âncora do gabarito | `G2_TERMO_REVELADO` (**falso positivo**) |
Veredito: **`N1_NAO_PROVADO`** (com e sem gates). Rodada: n=1 por prompt, **não libera nenhum prompt** (G4 exige n ≥ 20).

## Leitura (causas; as duas primeiras são hipóteses, não provadas)
1. **Fonte:** a citação veio com `publicidade y eficiência` (um "y" no lugar do "e"; única diferença em relação à fonte). Pode ter sido o Notebook ou a transcrição da Zapia (já houve erro de cópia de 1 caractere em rodadas do canal).
2. **Contraprova:** o hook v5 mandava abrir uma citação **sem exceção**; na contraprova a resposta correta não tem citação e a Zapia parou com `SEM_CITACAO`.
3. **Questão (falso positivo meu):** "Territórios" é a **alternativa E** e o estudante a vê; o termo secreto não faz sentido para uma questão que lista as alternativas.
4. O `CONTEUDO_EXTERNO_NA_RESPOSTA` que apareceu numa conferência manual veio de rodar **sem o texto do prompt** ("art. 37"); com o prompt o código volta a `[]`. O `volta_n1.py` (CLI) já passa o prompt dos comandos; o `prova_n1.sh conferir` não usa essa triagem.
5. **Pedagogia (observação, sem medida):** na fonte o Notebook fez **uma** pergunta (diferente da rodada 1); na questão devolveu a questão inteira com as alternativas e uma dica já no primeiro turno, sem revelar o gabarito nem a letra. Nenhuma resposta ofereceu ou executou busca na web.

## O que este resultado mudou (lote N1D-RESULTADO-E-HOOK-V6)
Hook **v6** (contraprova sem citação deixa `citacao_trecho` vazio; cópia caractere por caractere; 3947 caracteres), G2 da questão sem os termos que aparecem nas alternativas, roteiros E48 (preparo) e E57 corrigidos (o caminho foi **criar** hook novo) e item `N1-RODADA-5` (n1e) na fila.

## Limites
Autorrelato (B); uma execução por prompt; fonte de uma frase; não prova fidelidade, nem que a guarda do v5 funcione (nenhuma busca foi oferecida de novo), nem estabilidade do hook. A issue #35 **não deve ser fechada nem comentada** enquanto o hook estiver vivo; o hook é de uso único, e a Zapia **não consegue** desativá-lo sozinha (confirmar o estado é ato do proprietário). O anexo do `entrada` a esta sessão (escrita) é **exceção dele**; **a revogação é ato dele**.
