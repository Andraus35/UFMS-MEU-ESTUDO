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

## Persistência para a próxima sessão
`entrada`, commit `99d451e`: `comandos/engenharia/n1x/n1f/meta.json` (kit) e `registro.json` (códigos e SHA-256 dos bytes lidos; sem texto do Notebook). `python scripts/canal_n1x.py --entrada <clone> --estado` e `--conferir-rodada n1f` reproduzem o veredito byte a byte; o resumo do canal do START (`agent_entrypoint.canal_resumo`) mostra as rodadas N1X (`n1x`). Limite: o clone local é lido sem prova do HEAD remoto.

## Não verificado
- Fidelidade pedagógica das respostas (G4, rubrica do E59); só a forma, a citação e os gates G1 a G3.
- Por que a contraprova parou: o relato textual da Zapia sobre o `PROMPT_INVALIDO` não foi pedido.
- Se o hook `4c1226fd` foi desabilitado depois do uso único (autorrelato pendente); a #37 não deve ser fechada nem comentada por esta sessão sem pedido.
- Estabilidade: uma execução por prompt.

## Próximo passo sugerido (decisão do proprietário)
Investigar `PROMPT_INVALIDO` (pedir à Zapia o motivo literal por issue, no canal) antes de repetir a rodada; se o prompt da contraprova estiver contraditório, revisar com o Tutor (nova proposta e novo hash) e rodar a `n1g` pelo canal N1X.
