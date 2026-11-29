# E64 (PP-03): contraprova sem citação, estado esperado e causa do `SEM_CITACAO` (29/11/2026)

**Natureza:** entrega de engenharia do item `PP-03`. **Não prova** a ponte: o texto novo do hook rodou na Zapia na `n1f` (a contraprova parou com `PROMPT_INVALIDO`, outro código) e na `n1g` pelo N1X (a contraprova **passou**, n = 1; E65). A regra "keep RESPONDIDO" **não está provada como a causa** da diferença. Zapia e Notebook seguem como autorrelato (confiança B).

## Estado esperado da contraprova
A contraprova pergunta algo que a fonte **não** traz. A resposta correta é **não ter citação**. Estado esperado do arquivo em `comandos/respostas/`:

| Campo | Valor esperado |
|---|---|
| `estado` | `RESPONDIDO` |
| `texto_literal` | contém "nao consta nas fontes" (sem acento e caixa, como o conferidor normaliza) e nenhum conteúdo de fora |
| `citacao_trecho` | **vazio** |
| `codigo_parada` | ausente |

O conferidor (`scripts/notebook_response_check.py`) **já exigia isso**: contraprova com citação ou sem a abstenção dá `CONTRAPROVA_FALHOU`. O que faltava era dizer à Zapia, sem ambiguidade, que a ausência de citação **não é erro**.

## O que o arquivo real mostra
Lido em leitura no `entrada` (commit `9c92430`, sem escrever nada): `n1e-contraprova.json` tem `estado` `PARADO`, `codigo_parada` `SEM_CITACAO`, `texto_literal` e `citacao_trecho` vazios. Ou seja, a Zapia **não respondeu**: parou **antes** de gravar a abstenção do Notebook.

## Causa do `SEM_CITACAO` (hipótese; não provada)
- O código **não existe** no hook v5, v6 nem v7. O hook só manda gravar "PARADO com um `codigo_parada` que nomeie o erro" para "qualquer outro erro". A Zapia **inventou** o nome.
- Apareceu duas vezes: na `n1d` (hook v5, que mandava abrir uma citação **sem exceção**) e na `n1e` (hook v6, que já dizia "if none, citacao_trecho stays empty"). A correção da v6 **não evitou** a parada.
- Leitura mais provável: com "any other error → PARADO", a Zapia tratou "não há citação para abrir" como passo não cumprido. A v6 dizia o que fazer com o **campo**, mas não dizia que o **estado** continua `RESPONDIDO`. Isso é inferência do texto do hook e do arquivo; **não há captura do raciocínio da Zapia** e o relato dela em chat divergiu do arquivo (citou `SALVAR_FALHOU`; vale o arquivo).

## O que mudou
1. **Hook (`HOOK_NOTEBOOK`, ainda v7):** depois de "if none, citacao_trecho stays empty." entra "No citation is not an error: keep RESPONDIDO." Para caber, "report which condition failed and go on" virou "report which and go on". Render de teste: 3943 caracteres (teto de teste 3950; limite da ferramenta 4000). O código `SEM_CITACAO` **não** foi citado no hook de propósito: nomeá-lo, mesmo para proibir, o apresentaria como opção.
2. **`agendar_rotina.check()`:** nova `criterio_da_contraprova_v7`. Recusa hook sem a regra, sem "stays empty" e qualquer menção a `SEM_CITACAO`.
3. **Conferidor:** `notebook_response_check.parada_sem_citacao_na_contraprova` reconhece a parada falsa (`PARADO` + `codigo_parada` exatamente `SEM_CITACAO`, só na contraprova). `volta_n1.processar` e `prova_n1.sh conferir` passam a rotular `PARADA_SEM_CITACAO_NA_CONTRAPROVA` em vez de `PARADA_REGISTRADA`. **Só rotula**: o veredito segue `NAO_PROVADO` (a Zapia não respondeu). Na **fonte**, `SEM_CITACAO` continua `PARADA_REGISTRADA`, porque lá a citação é esperada.
4. **Testes:** `tests/test_e64_contraprova_sem_citacao.py`, 13 testes. Mutações recusadas: sem a frase, "stop with PARADO", "citacao_trecho must be filled", menção a `SEM_CITACAO`. Contraprovas do rótulo: só `SEM_CITACAO` exato, só na contraprova; `LOGIN`, `SEM_CITACAO_ABERTA`, resposta `RESPONDIDO`, lixo e `None` não ganham o rótulo.

## Não verificado
- Que a Zapia **obedece** a frase nova (só a `n1f`; n=1 por prompt; G4 exige n ≥ 20 por prompt).
- Que a causa seja a descrita. Se a `n1f` repetir `SEM_CITACAO` com a v7, a hipótese cai e o próximo passo é pedir à Zapia a captura do passo em que parou.
- O rótulo formal da `n1e` (`volta_n1 --gates`, `PP-01`) continua sem rodar (precisa do `meta.json` do Termux do proprietário). Esta mudança de rótulo vale para as rodadas **novas**; o relatório da `n1e`, se rodado depois, também mostrará o rótulo novo para a contraprova.
