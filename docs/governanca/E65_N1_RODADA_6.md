# E65 (resultado): N1, rodada 6 (`n1f`), 29/11/2026, **2 de 3 conferidas, 1 parada; não prova a ponte**

**Natureza:** registro do **resultado** da rodada, entrega do item `PP-04`. **Não é prova da ponte**: tudo o que a Zapia e o Notebook fazem é **autorrelato** (confiança B), conferido por código. n = 1 por prompt; o G4 exige n ≥ 20, então **nenhum prompt é liberado** por esta rodada. O preparo e o hook v7 estão em `E63` e `E64`.

## O que rodou
- **Kit n1f** preparado uma única vez e gravado no `entrada` (commit `de40a7c`): 3 comandos e 3 recibos sintéticos; a fonte `n1.txt` já existia com os mesmos bytes. Gravação conferida por leitura de volta (6 arquivos idênticos). Foi feito **por esta sessão**, não pelo Termux, a pedido do proprietário (que concedeu a escrita temporária no `entrada`).
- **Hook `4c1226fd`** (uso único; filtro `[Andraus35/ufms-meu-estudo-entrada] SINAL n1f`): criado pela Zapia em 3 mensagens. Relato dela (autorrelato): 3946 caracteres, pontas iguais às do texto gerado, quatro frases do v7 presentes e os trechos do meio `After 'Inserir' wait 10 s: source added = its text is in the Fontes li` e `if none, citacao_trecho stays empty. No citation is not an error: keep RESPONDID` **idênticos**. Conferido por código contra o texto renderizado.
- **Issue `SINAL n1f` (#37)**, aberta por esta sessão depois da frase `ABRIR SINAL n1f` do proprietário. Uma só.
- As 3 respostas apareceram em `comandos/respostas/` do `entrada` (commits `0d82a23`, `a59a8e4`, `b2fd31b`).

## Resultado (conferido por `canal_n1x.conferir_rodada`, determinístico)
| Comando | Estado no arquivo | Conferência |
|---|---|---|
| `n1f-fonte` | `RESPONDIDO` | `CONFERIDA`, com o código fino `CONTEUDO_EXTERNO_NA_RESPOSTA` (palavra de fora da fonte; **não inspecionada a fundo**) |
| `n1f-contraprova` | `PARADO`, `PROMPT_INVALIDO` | `PARADA_REGISTRADA` (**código novo**) |
| `n1f-questao` | `RESPONDIDO` | `CONFERIDA`, sem códigos finos nem de gate |

Veredito: `N1_NAO_PROVADO` (1 parada). Comandos íntegros nos três (hash recalculado em código).

## Leitura (hipóteses, não provadas)
1. **`SALVAR_FALHOU` não repetiu**: a fonte foi salva e respondeu. Compatível com o critério v7 (só a lista Fontes), mas **n = 1**: pode ser variação. Na n1e a mesma etapa tinha parado.
2. **`SEM_CITACAO` não repetiu**, mas a contraprova **parou por outro código**, `PROMPT_INVALIDO`, que **não consta de nenhuma versão do hook** (a Zapia o inventou, como o `SEM_CITACAO`). O prompt da contraprova diz "cite o trecho literal do caput" e, na mesma peça, manda responder **sem citação** quando a fonte não traz o ponto: pode ter parecido contraditório. **Hipótese, sem captura** do raciocínio dela.
3. O hook v7 mandava `keep RESPONDIDO` sem citação; mesmo assim a contraprova não respondeu. A regra da E64 **não foi suficiente** nesta execução (ou o motivo foi o prompt, ponto 2).

## Investigação do `PROMPT_INVALIDO` pelo canal de engenharia (29/11/2026, autorrelato B)
Feita **sem o proprietário copiar nada**, pelo hook ENG `9f622bbf`, pedidos gravados e conferidos em `comandos/engenharia/`:
- **`eng-0016` (`notebook_listar`):** a Zapia respondeu em cerca de 1 minuto (issue `ENG` #38; ela abriu a `RESP`). **A conferência recusou** a resposta com `SEGREDO_OU_DADO_PESSOAL`. Mascarando o trecho que casou (`999999-9999`), era um **falso positivo do regex de telefone dentro de um UUID de caderno**. Corrigido em `scripts/canal_engenharia.py` (`tem_telefone` tira só UUID exato antes de procurar; telefone ao lado, colado ou em UUID incompleto continua pego; 2 testes novos). Com a correção a resposta foi **aceita**; o conteúdo segue sendo dado não confiável.
- **Lista:** 25 cadernos; 9 de 29/11. Candidato da contraprova, **por posição** (a n1f roda fonte, contraprova e questão nessa ordem e a lista vem do mais novo ao mais antigo): o "Notebook sem título" na 2ª posição. **Hipótese minha**, não confirmada pela Zapia.
- **`eng-0017` (`notebook_relatar_tela` desse caderno):** aceita. A tela mostrou **0 fontes e tela em branco** ("Vamos iniciar seu notebook…"). Compatível com a contraprova ter parado **logo depois de criar o caderno, antes de pôr a fonte**, ou seja, antes de colar o prompt. **Não prova** que o caderno seja o da contraprova nem o motivo do `PROMPT_INVALIDO`: o canal só mostra a tela, não o raciocínio da Zapia.
- **Limite do canal:** não existe operação "perguntar o motivo"; a lista fechada tem `notebook_listar`, `notebook_relatar_tela`, `notebook_renomear` e duas do TEC.
- Os cadernos descartáveis acumulam (vários vazios de 28 e 29/11). Apagar é decisão do proprietário; o canal não apaga.

## Rodada `n1g` pelo canal N1X (29/11/2026, autorrelato B): 3 de 3 conferidas, n = 1
Mesma fonte e **mesmos prompts da n1f** (kit novo, nonce e hashes novos), executada pelo hook recorrente `6894e510` (E78), **um comando por vez**, sem o proprietário copiar nada. Gravada no `entrada` (kit `73e8829`; registro `ab99d4d`, em `comandos/engenharia/n1x/n1g/`).
| Comando | Respondida às (UTC) | Conferência |
|---|---|---|
| `n1g-fonte` | 21:53:47 | `CONFERIDA`, sem códigos de aviso nem de gate |
| `n1g-contraprova` | 21:58:35 | `CONFERIDA`: "não consta nas fontes", citação vazia |
| `n1g-questao` | 22:01:24 | `CONFERIDA`, sem códigos de aviso nem de gate |
Veredito do código: `PRONTO_PARA_O_TUTOR` (3 conferidas, 0 pendentes, 0 paradas, comandos íntegros). **Não prova a ponte:** n = 1 por prompt (G4 exige n ≥ 20), autorrelato da Zapia e do Notebook, e fidelidade pedagógica sem medida.
- **O `PROMPT_INVALIDO` da n1f não se repetiu** com o mesmo prompt de contraprova. Logo, o defeito **provavelmente não estava no prompt**; pode ter sido o texto do hook de uso único da n1f ou variação entre execuções (**as duas são hipóteses**).
- **1ª tentativa do N1X falhou por defeito do texto do hook (meu):** exigia `hash_corpo` "nos dois arquivos", mas só o recibo o tem. Corrigido e coberto por teste de regressão contra o kit real (ver E78 e E81).

## Persistência para a próxima sessão
`entrada`, commit `99d451e`: `comandos/engenharia/n1x/n1f/meta.json` (kit) e `registro.json` (códigos e SHA-256 dos bytes lidos; sem texto do Notebook). `python scripts/canal_n1x.py --entrada <clone> --estado` e `--conferir-rodada n1f` reproduzem o veredito byte a byte; o resumo do canal do START (`agent_entrypoint.canal_resumo`) mostra as rodadas N1X (`n1x`). Limite: o clone local é lido sem prova do HEAD remoto.

## Não verificado
- Fidelidade pedagógica das respostas (G4, rubrica do E59); só a forma, a citação e os gates G1 a G3.
- Por que a contraprova parou: o relato textual da Zapia sobre o `PROMPT_INVALIDO` não foi obtido (o canal ENG não tem operação para isso; ver a seção da investigação).
- Se o hook `4c1226fd` foi desabilitado depois do uso único (autorrelato pendente); a #37 não deve ser fechada nem comentada por esta sessão sem pedido.
- Estabilidade: uma execução por prompt.

## Próximo passo (SUPERADO em 29/11/2026: a `n1g` pelo N1X passou e o ASK não explica paradas; ver a seção da `n1g` e o E81)
~~Obter o motivo literal do `PROMPT_INVALIDO` (uma colagem curta na Zapia, ou aprovar uma operação de pergunta no canal) antes de repetir a rodada; se o prompt da contraprova estiver contraditório, revisar com o Tutor (nova proposta e novo hash) e rodar a `n1g` pelo canal N1X.~~
