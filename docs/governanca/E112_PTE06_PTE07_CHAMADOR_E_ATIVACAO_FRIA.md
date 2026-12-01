# E112 — PTE-06 (chamador testado) e PTE-07 (contabilidade da ativação fria), 01/12/2026

Lote B1-PONTE-3 (PR #252). **Registro de engenharia, não contrato.** Autorrelato da Zapia (confiança B); n = 1 por prompt nas rodadas reais; nada aqui libera o G4.

## PTE-06: chamador (`scripts/ponte_chamador.py`, `tests/test_ponte_chamador.py`)
- **Testes com `Operacoes` falsa:** 28 testes (caminho feliz, sem resposta no tempo → PENDENTE → decisor manda ESPERAR, só EXECUTAR executa, ação malformada, destino existente não sobrescreve, kit sem meta, prefixo, leitura de volta, falha de comando sem vazar saída). Mutantes aplicados à mão nas guardas (11): todos mortos depois de reforçar 3 testes (não há harness reproduzível commitado; **não** é o 21-de-21 do PTE-01).
- **Identidade do prompt para o G4:** SHA-256 de `params.prompt` (o `hash_corpo` muda a cada rodada porque o nome do comando entra no corpo). Só a versão **vigente** (a da rodada mais recente por tipo) entra na amostra; as anteriores ficam fora e aparecem em `rodadas_excluidas` (hoje: n1f e n1g). `executar` **recusa** kit cujo prompt difere da versão vigente: mudar o prompt reinicia a amostra e é decisão dele.
- **Correções achadas ao testar:** `proximo_prefixo` devolveria `n1a` no `entrada` real (lacuna antiga); agora vai sempre além da maior letra usada. O decisor agora recebe os ids de **todas** as rodadas (inclusive de versão antiga), nunca repete `eng-9NNN`.
- **Backfill:** `execucoes.json` de n1h, n1i e n1j gravado no `entrada` (commit `225cede`, lido de volta) a partir dos horários das issues (`origem: issues_do_github_backfill_01_12_2026`). Com ele o decisor sobre o histórico real deixa de parar por "sem horário" e a conta bate com a anterior (6 conferidas de 9; fonte 1 de 3, contraprova 3 de 3, questão 2 de 3).
- **`OperacoesReais` (git e gh):** escrita, mas só testada com executor falso (comandos, leitura de volta do commit remoto, espera por `RESP <id>`). **Nenhuma execução real.** A 1ª execução real e a colagem única do hook seguem sendo atos dele (PTE-05/PTE-06, `bloqueio`).

## PTE-07: ativação fria (`scripts/ponte_ativacao_fria.py`, `tests/test_ponte_ativacao_fria.py`)
Contabilidade **descritiva** por código, por posição na rodada (ordem dos ids), por rodada isolada e por intervalo desde a execução anterior (corte = mediana observada, sem número inventado). **Achado:** no histórico real (n = 9) a **posição e o tipo de prompt coincidem** (a fonte é sempre a 1ª): fonte falhou 2 de 3, contraprova 0 de 3, questão 1 de 3. Os dados **não** distinguem "ativação fria" de "a fonte é mais difícil". **Repetir só a fonte isolada também não separa**: é preciso rodar outro prompt na posição 1 (ex.: questão isolada) ou a fonte depois de outro comando. O relatório diz `testavel: false` em vez de concluir.

## Falta
Rodadas reais n1k em diante (uma por vez, canal N1X, pelo chamador ou à mão, só depois de ele aprovar o formato: pedido a ele); colagem do hook (ato dele); chaves do Corretor seguem relato dele, não verificado.
