# E83A: C5, rodada `n1h` com prompts emitidos pelo Tutor (30/11/2026), 3 de 3 conferidas; n = 1

**Natureza:** resultado parcial do item `CANAL-C5-C6` (o E83 só existe quando o C6 também estiver feito). **Não prova a ponte:** tudo o que a Zapia e o Notebook fazem é **autorrelato** (confiança B), conferido por código. n = 1 por prompt; o G4 exige n ≥ 20.

## O que o C5 pedia e o que foi feito
1. **Prompt emitido pelo Tutor (subagente), novo.** Um subagente Tutor (offline, só o arquivo de saída) escreveu `config/propostas_tutor_n1h.json` (rodada 3, `proposto_em` 2026-11-30, `autoria: subagent_tutor`), com redação nova (fonte, contraprova, questão com gabarito E e âncora na fonte). **Conferido por mim, por código:** os 3 prompts passam em `npv.validar`; `carregar_propostas` e `carregar_termos_secretos` rodam sem erro (hash do texto confere). A autoria é **declarada, não provada**; a qualidade pedagógica não foi medida.
2. **Validador e caixa.** `zapia_n1_prep.py` ganhou `--propostas` (as mesmas barreiras: autoria, validador, hash, âncora; teste em `tests/test_zapia_n1.py`, `PropostasNovasDoTutorTest`, com contraprova de arquivo adulterado). O kit **n1h** foi preparado **uma única vez** (comandos e recibos sintéticos `SINTETICO_MANUAL`; a caixa promoveu os 3) e gravado no `entrada` (`3300f00`; leitura de volta idêntica; fonte `n1.txt` com os mesmos bytes).
3. **N1X, um comando por vez** (issues `N1X n1h-fonte` #54, `n1h-contraprova` #56, `n1h-questao` #58): respostas em cerca de 160 s, 160 s e 200 s depois da campainha. Nenhuma recusa nem parada.
4. **Conferência por código** (`canal_n1x.py --conferir-rodada n1h`): `PRONTO_PARA_O_TUTOR`, 3 `CONFERIDA`, 0 pendentes, 0 paradas, comandos íntegros, sem códigos finos nem de gate (G1 a G3: 3 avaliadas, 3 limpas). Registro persistido no `entrada` (`c45458e`: `comandos/engenharia/n1x/n1h/meta.json` e `registro.json`).
5. **Relatório do Tutor e entrada do Coach** (`volta_n1.py --gates`): relatório com os 3 comandos (contraprova: "não consta nas fontes", citação vazia; fonte e questão: citação não vazia, sem conteúdo externo detectado) e `entrada_coach` `PRONTO_PARA_O_TUTOR`, 3 de 3, sem dado do aluno.

## Não provado
- n = 1 por prompt; a estabilidade (n ≥ 20) e a fidelidade pedagógica não foram medidas; o conteúdo da resposta é autorrelato.
- O gabarito é conferido só pela citação da âncora, não pela resposta do Notebook.
- A verificação do Tutor contra a fonte (S10-R7b) **não foi refeita** nesta rodada: o relatório lista só a forma.
- O Coach **não** consumiu a entrada: só foi gerada (`entrada_coach`).
- Não houve captura de tela do Notebook (`captura: ausente`).
- A ponte inteira (Tutor → Zapia → Gemini → Coach) segue não provada.

## Falta no item (C6)
O N1X ainda abre `RESP <nome>`; a decisão do proprietário é abrir `RESP eng-NNNN`. Isso muda o texto do hook N1X e exige a atualização curta do hook `6894e510` na Zapia (ato dele).
