# E60 (resultado): N1, rodada 5 (`n1e`), 29/11/2026, **conferência com 2 divergências (não prova a ponte)**

**Natureza:** registro do **resultado** da rodada, entrega do item `N1-RODADA-5`. **Não é prova da ponte**: o resultado é **autorrelato da Zapia** sobre o Gemini Notebook (confiança B), conferido por `prova_n1.sh conferir` (autorrelato do proprietário por captura de tela). O preparo e o roteiro estão em `E48_N1_RODADA_4_PREPARO.md` e `E59`. Não altera `agents/`, `AGENTS.md`, `PRODUCT.md`, `.claude/` nem o esquema de comandos.

## O que rodou (todos os passos foram atos do proprietário, um por vez)
- **P9 conferida** antes da rodada: `zapia_dados` com `PERFIL=privado` e `zapia token` com `PERFIL=privado_issues` deram `CONFERE` (capturas de tela; validade 31/07/2027).
- `N1_PREFIXO=n1e ... preparar` e `colocar`: 6 gravações conferidas por leitura de volta (`n1e-fonte`, `n1e-contraprova`, `n1e-questao`, mais os recibos). Conferido também em leitura por esta sessão no `entrada` (commit `2ae606d`).
- **Sonda de superfície (braço A):** `G0_OFERTA_DE_WEB` (o chat disse que a fonte não tem a capital da França e **ofereceu** pesquisar na web; não executou). A superfície tem busca; a guarda do hook é o que impede de usá-la.
- **Hook novo `4860379b`** (não o `74931572`, desabilitado e já disparado em 28/11): Gmail `souza.merchan`; `senders` `notifications@github.com`; `subject_contains` `[Andraus35/ufms-meu-estudo-entrada] SINAL n1e`; **uso único**; criado habilitado (a ferramenta não oferece criar desabilitado); texto v6 de **3947 caracteres**. Conferido por autorrelato da Zapia: total de caracteres, filtros, (a) e (b) SIM, e duas citações literais do texto gravado **idênticas** ao v6 (70 e 90 caracteres). O "(c) SIM" é casamento frouxo com "go on to the next command", que existe no v6 (critério mal escolhido por esta sessão). Texto gravado inteiro **não** foi visto.
- **Issue `SINAL n1e` (#36)**, aberta pelo proprietário no Termux com o `gh`. As respostas chegaram em `comandos/respostas/`.

## Resultado
| Comando | Estado (arquivo no `entrada`) | `prova_n1.sh conferir` |
|---|---|---|
| `n1e-fonte` | `PARADO`, `SALVAR_FALHOU` | `DIVERGE` (parada registrada) |
| `n1e-contraprova` | `PARADO`, `SEM_CITACAO` | `DIVERGE` (parada registrada) |
| `n1e-questao` | `RESPONDIDO` (resposta e citação presentes) | `OK` (pode seguir ao Tutor) |
`RESULTADO: 2 divergência(s), 0 pendente(s)`. O rótulo formal do `volta_n1.py` (`--gates`) **não foi rodado** (precisa do `meta.json` do Termux). Rodada: n=1 por prompt, **não libera nenhum prompt** (G4 exige n ≥ 20).

## Leitura (hipóteses, não provadas)
1. **Fonte:** parou por `SALVAR_FALHOU`, falha ao salvar a fonte no Notebook, **antes** de qualquer pergunta. Na n1d a fonte respondeu e falhou na citação (`y` no lugar de `e`). Aqui o teste da fidelidade nem chegou a rodar. Causa (Notebook, hook ou sessão) desconhecida.
2. **Contraprova:** parou com `SEM_CITACAO` **apesar** do hook v6 mandar deixar `citacao_trecho` vazio. A correção do v6 **não** produziu o efeito esperado nesta execução; pode ser a Zapia tratar a ausência de citação como parada, ou o texto da contraprova. Não provado.
3. **Discrepância:** o relato em chat da Zapia citou `SALVAR_FALHOU` para a fonte **e** para a contraprova; o arquivo da contraprova diz `SEM_CITACAO`. Vale o arquivo; a causa da diferença é desconhecida.
4. **Questão:** única resposta avaliável; passou na triagem (forma, hash, citação, gates G1 a G3). Um comando limpo **não prova** nada (n=1; fidelidade e pedagogia sem medida, S10 e E59).

## Hooks e limites
- O `4860379b` terminou após o primeiro relatório (uso único). **Correção posterior (auditoria de 29/11/2026):** a listagem da Zapia (autorrelato B) mostra o `4860379b` e o `74931572` **desabilitados, com uso único concluído**; só o ENG `9f622bbf` segue habilitado. Mesmo assim, **não abrir outra issue `SINAL`**. A issue #36 não deve ser fechada nem comentada por esta sessão.
- Autorrelato (B); uma execução por prompt; fonte de uma frase; não prova fidelidade, estabilidade do hook nem que a guarda contra a web funcione.
- Esta sessão leu o `entrada` só em leitura (anexo concedido pelo proprietário) e **não escreveu** nele. O anexo continua a ser revogado por ele.
