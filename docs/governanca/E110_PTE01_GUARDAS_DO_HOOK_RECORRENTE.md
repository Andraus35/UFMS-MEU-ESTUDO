# E110 — PTE-01: guardas do hook recorrente da amostra da ponte (PP-05; lote B1-PONTE, PR #250)

**Natureza:** biblioteca offline e desenho, **nada ligado**. Decisão dele (01/12/2026): o PP-05 (amostra n >= 20 por prompt, G4) será por **hook recorrente com guardas**. Esta entrega é só o **decisor das guardas** (`scripts/ponte_amostra_guardas.py`, `tests/test_ponte_amostra_guardas.py`, 33 testes) e o script de mutação reproduzível (`scripts/mutar_ponte_amostra_guardas.py`: 21 mutantes, 21 mortos em 01/12/2026, com os testes verdes sem mutação como base). Não cria o hook, não toca a Zapia nem o `entrada` e não prova a ponte.

## O que o decisor faz
Recebe o histórico (itens do `registro.json` das rodadas, com o horário da **primeira observação do runner**), os **limites aprovados por ele** e o relógio, e devolve **uma** ação: `EXECUTAR` (um comando, com `prompt` e `eng_id`), `ESPERAR`, `PARAR` ou `CONCLUIR`. Ordem das barreiras: parada manual; limites aprovados; gate grave; código desconhecido; paradas de ambiente seguidas; ativação pendente; amostra esgotada ou completa; orçamento diário; intervalo mínimo; tentativas por comando; faixa de ids.
- **Falha fechada:** sem limites aprovados por ele (`aprovado_por = "proprietario"`, todas as chaves, tipos certos), o resultado é sempre `PARAR`. **Nenhum número é embutido**; os do teste são sintéticos e marcados.
- **Ambiente x conteúdo (E109):** parada `SALVAR_FALHOU` e `CONTA_ERRADA` contam como **ambiente**; comando recusado é **conteúdo**; qualquer outro código de parada é **desconhecido** e **para tudo**. A taxa do G4 sai com **os dois denominadores** (só conteúdo e pior caso) usando o `g4_taxa` já aprovado (n >= 20, limite inferior de Wilson >= 0,80); qual denominador vale para o n é escolha dele (`contar_ambiente_no_n`).
- **Param tudo, sem repetir:** gate G2 (gabarito ou termo revelado), resposta de fora da fonte (G0) e oferta de web (G0 e G1).
- **Idempotência:** um `eng-NNNN` por execução, faixa 9000 a 9999, sem reuso (nem o declarado fora do histórico).

## A amostra segue até liberar (achado da própria conta)
Com o G4 aprovado (n >= 20 e limite inferior de Wilson >= 0,80), **n = 20 só libera com zero falhas** (19 de 20 dá 0,764). Com 1 falha o menor n que libera é 25; com 2, 33; com 3, 40. Por isso o decisor **não para em n_alvo**: cada prompt fica `LIBERADO`, `PRECISA` (segue juntando) ou `ESGOTADO` (chegou ao `n_maximo` sem liberar: `PARAR` e chama ele). Defeito do meu primeiro desenho (parar em n fixo), achado ao calcular o G4 e corrigido antes de ligar qualquer coisa.

## Limites que ELE precisa aprovar (nenhum foi inventado)
`n_alvo` (não pode ficar abaixo do mínimo do G4), `n_maximo`, `max_tentativas_por_comando`, `max_paradas_ambiente_seguidas`, `max_execucoes_por_dia`, `intervalo_minimo_segundos`, `contar_ambiente_no_n`, com `aprovado_por` e `aprovado_em`. O arquivo `config/ponte_amostra_limites.json` **não existe** de propósito: sem ele nada executa. Proposta de valores a partir das rodadas medidas (E109: respostas em 2 a 3 minutos por comando; 3 paradas em 9 execuções) fica no item `PTE-02`, para ele aprovar.

## O que NÃO está feito
1. **Hook:** o texto do hook recorrente (limite de 4.000 caracteres) e a colagem única são ato dele; o texto precisa ser **derivado por código** das guardas, como o do N1X. **Não existe ainda.**
2. **Chamador real:** nada lê o `registro.json`, escolhe o comando e abre a issue; hoje isso foi feito à mão pelo orquestrador (rodada `n1j`).
3. **A classificação dos códigos** (ambiente x conteúdo) é minha, pelo nome; a Zapia não explicou a causa de nenhuma parada. Código novo cai em **desconhecido** e para tudo.
4. O horário `em` precisa ser o da **primeira observação do runner**; um horário declarado pela Zapia seria autodeclarado.
5. n = 3 rodadas, autorrelato (B): isto não libera prompt algum.

## Mutação (resposta ao achado 6 do E102)
`python scripts/mutar_ponte_amostra_guardas.py` (manual, não roda na CI): 21 mutantes das barreiras, 21 mortos. Dois sobreviveram na primeira rodada e viraram testes de fronteira (código `SEM_CITACAO` como desconhecido e o último id da faixa); um terceiro era equivalente e o código redundante foi removido. **Defeito do próprio script, achado no meio:** ele não conferia que os testes passam sem mutação, então um erro de sintaxe contava como "todos mortos"; agora ele recusa rodar se a base não estiver verde. Limite: mutantes escolhidos por mim, não exaustivos.
