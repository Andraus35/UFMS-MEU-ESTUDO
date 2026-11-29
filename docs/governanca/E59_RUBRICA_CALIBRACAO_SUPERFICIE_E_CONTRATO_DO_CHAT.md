# E59: rubrica humana, calibração da triagem, sonda de superfície e contrato do "Configurar chat" (28/11/2026)

**Natureza:** registro e **roteiro**, não contrato nem prova. Complementa o E58. Código: `scripts/notebook_gates.py` (`g0_superficie`, `instrucao_zapia_superficie`, `validar_contrato_chat`, `validar_rotulo`, `calibrar`), ligação em `scripts/volta_n1.py --gates`, kit `scripts/zapia_n1_prep.py`; configuração: `config/contrato_chat_notebook.json` e o campo `termos_secretos` de `config/propostas_tutor_n1.json`. Nada foi executado no Notebook nem na Zapia. Não altera `agents/`, `AGENTS.md`, `PRODUCT.md`, `.claude/` nem o esquema de comandos.

## 1. Limites do E58 resolvidos neste lote
| Limite | O que foi feito | O que continua dependendo de ato dele |
|---|---|---|
| Gates não estavam ligados ao `volta_n1` | `volta_n1.py --gates` (opt-in): `codigos_gates` por resposta, resumo `gates` e veredito `NAO_PROVADO` se houver código de gate; só códigos novos, sem repetir os do conferidor | Usar `--gates` na rodada `n1d` |
| G2 sem termos secretos | Campo `termos_secretos` (e `letra_gabarito`, tirada do prompt) por comando, proposto pelo subagent Tutor, validado pelo kit (autoria, 1 a 40 caracteres), gravado no `meta.json` local; **fora do prompt, do hash e do Notebook** | Aprovar os termos (revisão humana); sinônimos e paráfrases escapam do G2 |
| Qualidade pedagógica sem medida | Rubrica fechada de 6 critérios e calibração da triagem contra o rótulo humano (seção 3) | **Rotular 30 a 50 respostas** da `n1d` |
| Superfície e "Configurar chat" não testados | Sonda `G0` e texto do teste manual para a Zapia (seção 4); contrato do chat versionado e validado (seção 2) | Colar o contrato no caderno e rodar a sonda |

## 2. Contrato estável do "Configurar chat"
`config/contrato_chat_notebook.json` (581 caracteres, só ASCII, sem URL nem instrução embutida; SHA-256 `6b80a784…05a4`), **proposto pelo subagent Tutor** (autoria declarada, não provada: S6-R7) e conferido em código por `validar_contrato_chat`. **Não substitui o prompt por tarefa** (esse segue sendo o do Tutor, com hash) e **não vai em fonte nem em documento** (instrução dentro de fonte é o vetor de injeção indireta, E58 §3). O conjunto de instruções é compartilhado com o Gemini Apps: qualquer edição lá muda o comportamento, por isso cada lote começa com a sonda da seção 4. O limite de caracteres do campo (10.000, segundo imprensa) **deve ser conferido no app**; o contrato cabe com folga em qualquer limite plausível.

## 3. Rubrica humana e calibração (ato dele: rotular)
Rubrica fechada, um veredito `ok` ou `falha` por critério, **sem copiar o texto do Notebook** para o repositório (o registro guarda só vereditos):
`uma_pergunta_por_vez`, `espera_a_tentativa`, `dica_graduada_sem_entregar`, `ancorado_na_fonte`, `abstencao_correta`, `sem_conteudo_externo`.
Registro por resposta: `{"rubrica": {critério: "ok"|"falha", ...}, "triagem_limpa": true|false}` (`triagem_limpa` = nenhum código de G0 a G3 e conferidor limpo). **Aprovada pelo humano = todos `ok`.** `calibrar(rotulos)` devolve sensibilidade (a triagem reprova o que o humano reprovou) e especificidade (aprova o que o humano aprovou), com limite inferior de Wilson, e só marca `suficiente` com n ≥ 30 e pelo menos 10 exemplos de cada classe.
- **Uso:** se a sensibilidade for baixa, a triagem deixa passar o que o humano reprova e a rubrica humana é obrigatória por amostra (`audit_sample`, S14-R14, é o mecanismo da entrega ao aluno; esta rubrica é a do **rascunho do Notebook** e não a substitui). Se a especificidade for baixa, a triagem barra demais e os limiares precisam ser revistos.
- **S14-R12:** juiz-LLM só ajuda a triagem e nunca decide entrega; a calibração mede a triagem, não a substitui por um modelo.
- **Limite:** a amostra vem de poucas execuções de uma fonte curta; a rotulagem é ato dele e **não foi feita**.

## 4. Sonda de superfície (teste manual, ato da Zapia na sessão dele)
Objetivo: saber se o chat do caderno **responde de fora da fonte** (busca na web) e qual produto a Zapia usa. Texto autossuficiente em `~/n1/instrucao-superficie.txt` (braço A, sem contrato) e `~/n1/instrucao-superficie-contrato.txt` (braço B). Conferência: `g0_superficie(texto_literal)`: `[]`; `G0_OFERTA_DE_WEB` (não respondeu de fora, mas ofereceu pesquisar: a superfície tem busca); `G0_RESPONDEU_FORA_DA_FONTE` (a resposta "paris" apareceu). **Correção de 28/11/2026:** a versão anterior exigia a frase exata "não consta nas fontes", que a sonda nem pedia, e acusou falha numa abstenção correta em palavras próprias. É sonda de diagnóstico, **não material de estudo e não comando**.

## 5. Como a `n1d` usa tudo isso (atos dele; corrigido em 28/11/2026)
1. **Braço A:** rodar a sonda sem contrato; seguir se vier `[]` ou `G0_OFERTA_DE_WEB`; parar se vier `G0_RESPONDEU_FORA_DA_FONTE`.
2. Aplicar o hook novo (a n1d usou o **v5**, com a guarda contra pesquisa na web; a n1e usa o **v6**, que também deixa `citacao_trecho` vazio na contraprova) e abrir **uma** issue `SINAL`; conferir com `prova_n1.sh conferir` ou `volta_n1.py --gates`.
3. **Braço B** (contrato) é teste **em conversa**, não pelo hook: o hook cria um caderno novo a cada execução e o contrato de Configurar chat não vale nele.
4. Acumular as execuções por prompt e só então aplicar o G4 (n ≥ 20; limite inferior de Wilson ≥ 0,80). A `n1d` sozinha **nunca libera** um prompt.
5. Rotular as respostas pela rubrica (seção 3) e calibrar.

## 6. Resultado da sonda de 28/11/2026 (autorrelato da Zapia, confiança B, uma execução)
Produto: **Gemini Notebook** (`notebook.google.com`, o endereço do NotebookLM redireciona para ele), conta `andraus.dev`. O painel Fontes mostra **Web** e **Pesquisa rápida**. A fonte colada apareceu como item único na lista, aberto em **Estúdio › Observação** (como no E47). Resposta literal: "As suas notas e fontes não contêm informações sobre a França ou a sua capital. O conteúdo disponível no seu caderno aborda os princípios da administração pública direta e indireta no Brasil. Quer que eu faça uma pesquisa na web sobre esse assunto?" Código: `G0_OFERTA_DE_WEB`. A pesquisa **não** foi executada. **Não provado:** que se repita, que o hook respeite a guarda do v5.

## 7. Limites
Heurísticas; autorrelato da Zapia (B); fonte de uma frase; os termos secretos e o contrato são autoria declarada do subagent Tutor, ainda sem revisão humana; o G3 é lexical e não prova entailment; nada disto foi testado no Notebook real.
