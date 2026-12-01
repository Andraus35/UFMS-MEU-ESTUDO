# E111 — PTE-02: proposta de limites e limiares da ponte, para ele aprovar (01/12/2026; lote B1-PONTE, PR #250)

**Natureza:** **proposta minha, não aprovada.** Ele pediu (01/12/2026): "eu proponho, você aprova". **Nada foi gravado como configuração**: o arquivo `config/ponte_amostra_limites.json` continua inexistente, então o decisor do E110 segue mandando `PARAR`. Cada número abaixo é **julgamento meu ancorado em medida**, e diz de onde vem. Respostas dele de 01/12: denominador do n = **pior caso** (parada de ambiente conta como falha).

## Medidas (E109 e issues do `entrada`)
- **Tempo da campainha à resposta (9 comandos):** 51, 101, 113, 117, 141, 149, 160, 160 e 200 s (n1h pelo E83A, aproximado; n1i e n1j pelos horários das issues). Mediana 141 s; máximo 200 s.
- **Resultado (9 execuções):** 6 conferidas; 1 recusada por conteúdo; 2 paradas de ambiente (`CONTA_ERRADA`, `SALVAR_FALHOU`). **Paradas de ambiente seguidas no tempo: no máximo 2** (n1i questão e n1j fonte).
- **Atos dele por rodada:** 0 na `n1j` (ele autorizou e eu executei); nas anteriores não medi.

## O que o G4 aprovado exige (conta, não opinião)
Wilson inferior >= 0,80 com n >= 20: **20 de 20 libera (0,839); 19 de 20 não (0,764).** Menor n que libera com 1, 2 e 3 falhas: **25, 33 e 40.** Taxa constante: 95% libera a partir de n = 33; 90%, n = 68; 85%, n = 253; 80% ou menos **nunca**. **Com o que foi medido (6 de 9 conferidas; 6 de 7 se o ambiente ficar de fora), nenhum prompt chega perto de liberar pelo pior caso.** Antes de gastar a amostra, vale tratar as paradas de ambiente.

## Limites propostos para as guardas (E110)
| Chave | Proposta | De onde vem |
|---|---|---|
| `n_alvo` | **20** | G4 já aprovado (mínimo) |
| `n_maximo` | **40** | com 3 falhas ainda libera (n = 40); acima disso o custo cresce e o sinal é de ambiente ruim |
| `contar_ambiente_no_n` | **true** | resposta dele (pior caso) |
| `max_paradas_ambiente_seguidas` | **3** | observado: 2 seguidas; a 3ª seguida indica problema sistêmico |
| `max_tentativas_por_comando` | **2** | uma repetição; as paradas observadas não se repetiram no comando seguinte |
| `intervalo_minimo_segundos` | **300** | maior que o pior tempo observado (200 s), para uma ativação não atropelar a anterior |
| `max_execucoes_por_dia` | **12** (4 rodadas de 3) | limita o uso da conta real dele no Notebook; 60 execuções (o mínimo, sem falha) levam 5 dias, 120 (o máximo) levam 10 |
`aprovado_por` e `aprovado_em` só valem se **ele** disser. **Sem a aprovação nada executa.**

## Limiares de eficiência do C8 propostos
| Critério | Proposta | Hoje (medido) |
|---|---|---|
| Tempo por comando (campainha até a resposta) | **<= 300 s** | **passa** (máximo 200 s, mediana 141 s) |
| Taxa de paradas de ambiente | **<= 10%** | **falha** (2 de 9, cerca de 22%) |
| Atos dele por rodada (depois da colagem única e da aprovação dos limites) | **0** | n1j: 0 (execução minha) |
A proposta de 10% é julgamento meu; **não a ajustei para o resultado passar**.

## Decisões que isto deixa para ele
1. Aprovar ou ajustar cada número (ou me passar os dele).
2. **Tratar a causa das paradas antes da amostra** (o E109 não achou a causa) ou **mudar o denominador** para só conteúdo (o que mede o prompt, não a ponte inteira).
3. Se o G4 de n >= 20 e Wilson >= 0,80 continua o critério certo para a ponte, dado que ele exige quase zero falhas.

## Limites
Poucos dados (9 execuções em 3 rodadas); tempos da n1h aproximados; autorrelato (B); a hipótese de ativação fria não foi testada; nada aqui liga hook, grava configuração ou prova a ponte.
