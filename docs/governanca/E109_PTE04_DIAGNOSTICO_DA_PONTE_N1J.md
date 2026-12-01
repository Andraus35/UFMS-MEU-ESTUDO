# E109 — PTE-04: diagnóstico das paradas da ponte pela rodada `n1j` (01/12/2026; lote B1-PONTE, PR #250)

**Natureza:** diagnóstico por reexecução, **não prova da ponte**. Pedido dele (01/12/2026): "Rode você mesmo; use o hook do canal de engenharia". Tudo o que a Zapia e o Notebook dizem é **autorrelato (confiança B)**, conferido por código; n = 1 por prompt por rodada; os textos das respostas **não** foram copiados para cá.

## O que foi feito
Kit sintético `n1j` (mesmos 3 comandos da `n1h`, `config/propostas_tutor_n1h.json`; sem dado pessoal) gravado no `entrada` (`e0ba66b`, por `git push` do clone: o proxy da sessão bloqueia a API de arquivos); uma issue `N1X` por comando, **uma de cada vez** (#66, #68 e #70; ids `eng-9004` a `eng-9006`); cada resposta chegou em cerca de 2 a 3 minutos (`RESP eng-9004` às 12:36, `9005` às 12:39 e `9006` às 12:42 UTC). Conferência: `canal_n1x.py --conferir-rodada n1j` (registro persistido em `comandos/engenharia/n1x/n1j/`, `0322ac3`).

## Resultado da `n1j`
| Comando | Resultado | Código |
|---|---|---|
| `n1j-fonte` (`eng-9004`) | **PARADO** | `SALVAR_FALHOU` (resposta sem texto nem citação) |
| `n1j-contraprova` (`eng-9005`) | CONFERIDA | contraprova com citação vazia, como exigido |
| `n1j-questao` (`eng-9006`) | CONFERIDA | gates G1 a G3 limpos |
Veredito oficial: **`N1_NAO_PROVADO`** (2 conferidas, 1 parada, 0 pendentes; comandos íntegros).

## Comparação das três rodadas dos mesmos comandos
| Comando | `n1h` (29 a 30/11) | `n1i` (30/11) | `n1j` (01/12) |
|---|---|---|---|
| fonte | conferida | **recusada**: `SEM_CITACAO_ABERTA` | **parada**: `SALVAR_FALHOU` |
| contraprova | conferida | conferida | conferida |
| questão | conferida | **parada**: `CONTA_ERRADA` | conferida |
Total: **6 de 9 conferidas**; a contraprova 3 de 3; a fonte 1 de 3; a questão 2 de 3. **Cada falha teve um código diferente** (`SEM_CITACAO_ABERTA`, `CONTA_ERRADA`, `SALVAR_FALHOU`); nenhuma se repetiu na rodada seguinte.

## Leitura (hipóteses, não provas)
1. **As falhas são intermitentes e de tipos diferentes**, não um defeito fixo de um comando: o mesmo comando da `n1h` passou 3 de 3 e depois falhou em rodadas distintas.
2. **A fonte falhou nas duas últimas rodadas, e nas duas era o primeiro comando da rodada** (`eng-9001` e `eng-9004`); na `n1h`, também primeiro, passou. Hipótese não verificada: ativação "fria" do hook ou do Notebook. Com n = 3 não há como separar isso do acaso.
3. **`SALVAR_FALHOU` e `CONTA_ERRADA` parecem falhas do ambiente** (salvar a fonte e selecionar a conta do Notebook), enquanto `SEM_CITACAO_ABERTA` é falha do conteúdo da resposta. A classificação é minha, pelo nome do código; a Zapia não explicou a causa.
4. **A causa de cada parada continua desconhecida.** O canal de pergunta (ASK, `explicar_parada`) não ajuda: o E79 registra que a Zapia não tem memória nem registro da execução (`sem registro`). Não repeti a pergunta.

## O que isto muda no desenho (insumo do PTE-01)
- O hook recorrente do PP-05 **não pode contar toda parada como falha do prompt**: parar por falha de ambiente (`SALVAR_FALHOU`, `CONTA_ERRADA`) e recusar por conteúdo (`SEM_CITACAO_ABERTA`) precisam de **contabilidade separada** na amostra do G4, senão a taxa de sucesso mede o ambiente, não o prompt.
- Faltam as **regras de repetição**: se, quando e quantas vezes repetir um comando parado, e quando **parar de vez** (por código e por tempo). Os limites são decisão dele; não inventei nenhum.
- A amostra de n >= 20 também dirá se o primeiro comando da rodada falha mais (hipótese 2).

## Limites
n = 1 por prompt por rodada e 3 rodadas; autorrelato (B); comandos sintéticos de uma fonte curta (Constituição, art. 37, caput); a causa de nenhuma parada foi encontrada; o Notebook e a conta Google da Zapia não foram observados por mim. Nada aqui libera prompt (o G4 exige n >= 20) nem prova a ponte.
