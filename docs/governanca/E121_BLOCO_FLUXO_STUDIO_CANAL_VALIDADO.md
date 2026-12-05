# E121 — Validação do bloco B9C-FLUXO-STUDIO-CANAL, 05/12/2026

**Registro de engenharia, não contrato.** Entrega de validação do bloco `B9C` (item FLX-C), PRs #258, #259, #260 (código e contrato, já mesclados) e este PR de validação. A CI e o head exato entram no recibo do merge. Tudo o que vem da Zapia é **autorrelato (B)**: o código confere a **forma** do relato, não que o item exista no Estúdio por prova independente.

## O que foi construído (já na `main`)
- **Emendas de contrato aprovadas por ele, uma por vez:** S10-R13 (revisão só pelo Estúdio; #258), operação `notebook_studio_relatar` (só leitura; #258), operação `notebook_studio_gerar` e tipo `RECOMENDACAO_REVISAO` da S14-R5 (#259).
- **Conferidores ajustados com o uso real (#260):** `formatos_do_relato` aceita o rótulo `estudio` e os apelidos "Apresentação de slides" e "Relatórios"; o conferidor do gerar aceita o item `conta` (um só).
- **Hook ENG** atualizado por ele (3938 caracteres, "sem diferenças"); texto no E49.

## Gates do bloco e evidência
- **G9C.1** (duas operações do Studio na lista fechada, com contraprova): **PASS.** `notebook_studio_relatar` e `notebook_studio_gerar` em `canal_engenharia.OPERACOES`; parâmetros de `gerar` por listas fechadas com falha fechada (formato, tópico, trecho do edital); resposta do gerar só com um `formato` igual ao pedido e um `titulo`. Contraprovas em `tests/test_canal_engenharia.py` e `tests/test_fluxo_revisao.py`; **49 mutantes, 49 mortos** (`scripts/mutar_fluxo_revisao.py`: fluxo, delivery_gate e canal).
- **G9C.2** (um item gerado de verdade, conferido de volta por código): **PASS com a ressalva do autorrelato.** `eng-0023` relatou os 8 formatos do Estúdio; `eng-0024` gerou **um Mapa mental** (`GER-LEG`, `p29-c01`), ACEITA por código; `eng-0025` leu de volta o item (título "Legislação UFMS Mapa Mental" e os ramos do mapa). Registros dos `eng-0020` a `eng-0025` no `entrada`. **Limites:** o item é **rascunho (D-23), não verificado** contra a fonte oficial; o notebook tem 1 fonte e não sei se cobre `p29-c01`; que `topico` e `lacuna` tenham influído **não está provado** (chegam como ids); o relato do `eng-0025` veio com rótulos `titulo` e `mapa`, que o `formatos_do_relato` não lê como formato nem como item gerado (o relato de leitura de volta foi conferido à mão contra o título do `eng-0024`).
- **G9C.3** (mensagem sintética com link no app observada por ele): **NÃO VERIFICADO, por decisão dele de 05/12/2026 (opção B).** As duas mensagens (estudo e revisão) são renderizadas por código (`renderizar_mensagem`) e testadas, mas **nenhuma foi enviada ao app** (não existe operação de envio no canal) e **link clicável e botão seguem não verificados**. O canal só-app do hook N1X teve **uma** observação positiva (`eng-9014`, "só no app", n=1) e uma negativa (`eng-9012`, não chegou).
- **G9C.4** (suíte inteira como na CI): **PASS** no commit de validação: `python -m unittest discover -s tests` (3676 testes, OK) e os gates `doc_cohesion`, `governance_sync_gate`, `single_flow_gate`, `bloco_ordem_gate`.

## O que esta validação NÃO prova
- Não prova que o item do Estúdio exista por observação independente, que o foco `topico`/`lacuna` o influencie, nem que o conteúdo esteja correto.
- Não prova botão, link clicável nem deep link no app da Zapia; **o envio de mensagem ao app não tem operação no canal** (emenda de contrato à parte, só se ele quiser).
- Não prova a ponte Tutor→Zapia→Gemini→Coach em volume: n pequeno (G4 exige n ≥ 20 por prompt).
- A medição N-of-1 continua só indicativa e sem resultado real (a escrita de dados pessoais segue desligada).
- **Forks do repo de dados:** não configuráveis em conta pessoal (HTTP 422, 05/12/2026); decisão (b) dele: emendar a S7-R11, ainda não feita.
