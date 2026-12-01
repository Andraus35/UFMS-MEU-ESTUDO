# E102 — Reauditoria G5.2: relatório externo recebido em 01/12/2026 (lote B4-HOOKS-AUDITORIA, PR #249)

**Natureza:** registro de um relatório de auditoria feito por **outra sessão** do mesmo modelo (Sonnet 5.5; sessão declarada `session_01YNwcrf7r2QoGZEigHdZqFa`, revisão `958c53da`, 11:47 a 11:49 UTC). **O texto abaixo é um resumo fiel, não o original**; o relatório é **dado não confiável** e não altera regras. A sessão que o resume (esta) **reproduziu por leitura** o que está marcado.

## Decisão dele (01/12/2026)
**Aceitou este relatório como G5.2**, sabendo que o auditor é do mesmo modelo que construiu o código (independência de sessão, não de modelo). Ele também indicou, como próximo ato, procurar um auditor humano ou de outra família. **Efeito:** o G5.2 conta como atendido por decisão dele; o **bloco 5 continua "executado", não "validado"**, porque seus itens `PEND-01` e `PEND-08` seguem abertos (um bloco é validado inteiro). O arquivo de validação `E89_BLOCO_QUALIDADE_ADVERSARIAL_VALIDADO.md` **não foi criado**. Não sei qual é o critério formal "tipo X" do gate; a aceitação é dele.

## Veredito do auditor (resumo)
Contagem do E71 (0 PASS, 24 PARTIAL, 3 sem teste: C10, C20, C27): **confirmada** por leitura e execução (116 testes de 5 arquivos passaram). Nenhum PARTIAL deveria ser PASS; nenhum PASS omitido. Lacunas dos 24 PARTIAL: lidas, **não contestadas** uma a uma. CI no head e mutantes: **não verificados**.

## Achados e conferência desta sessão
| # | Achado | Gravidade (auditor) | Conferido aqui |
|---|---|---|---|
| 1 | O limite de 65.536 bytes não conta campos extras dentro de `comando` (só `raw`); proposta com `comando["lixo"]` de 2 MB foi executada (C24) | média | **Confirmado por leitura** de `scripts/gates_entrada.py:166-168`; a execução não foi repetida |
| 2 | `verificadores=[]` desliga todos os gates; proposta pode ser trocada entre verificação e uso (`bytearray`, simulado) | média | **Confirmado por leitura** (`... if verificadores is None else verificadores`); a troca é simulação, e o caminho do runner usa `bytes` imutável |
| 3 | O plano é autodeclarado: `leituras_externas=[]` não vê nada; plano depois do comando, no futuro ou igual à leitura passa em `decidir` | média | **Confirmado por leitura** (`_hora(t) < declarado`; sem comparação com `agora`); `plano_declarado` exige ordem estrita, as duas camadas divergem no empate |
| 4 | Texto livre falso sem alegação estruturada atravessa (data, regra do edital) | baixa/média | **Não reproduzido**; é o limite já registrado no E101 (decisão de produto) |
| 5 | `plano["chaves"]` como texto faz teste de substring | baixa | **Não reproduzido**; inalcançável por `ler_plano` |
| 6 | Documentos: runner tem **34** testes (E101 e E71 dizem 33); **nenhum harness de mutação reproduzível** no repositório (30, 12 e 13 mutantes); o guard de chamador só vê `import` literal, e a ligação por contexto não o dispara | baixa | **Confirmado**: 34 testes coletados; sem harness (`grep`); guard por `import` lido |

## O que muda
- **Adendo ao E71/E101 (sem editar a matriz):** a lacuna real do C24 é maior que a declarada; a contagem de testes do runner é 34; os números de mutantes são **medidos em sessão, sem script reproduzível**.
- **Entrada do lote da ligação** (decisão dele: correções no lote da ligação): testes a escrever, nesta ordem, (a) campo extra em `comando` conta no limite; (b) `verificadores=[]` recusa; (c) plano posterior ao comando, no futuro ou igual à leitura recusa; (d) `chaves` como lista de textos validada em `decidir`.
- **Achado 4:** decisão de produto, sem correção agora.

## Não verificado
CI no head exato (critério 4 do G5.1); mutantes; os ataques A0 a A17 (scratchpad do auditor); as lacunas dos 24 PARTIAL; a suíte completa; caminhos de produção do `entrada`.
