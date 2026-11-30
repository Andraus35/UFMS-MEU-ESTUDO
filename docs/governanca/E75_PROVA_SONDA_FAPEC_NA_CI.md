# E75: a sonda FAPEC provada na CI (item PP-15), 30/11/2026

**Natureza:** entrega do item `PP-15` (gate G3.2 do bloco 3: "a sonda FAPEC executada na CI com a conclusão lida de volta; mudança observada registrada e nunca presumida"). O disparo manual (`workflow_dispatch`) foi **autorizado por ele** em 30/11/2026. Evidência em `E75_EVIDENCIA_SONDA_20261130.json`. A sonda é só leitura: não grava no repositório.

## O que foi provado
- **Disparo e leitura de volta:** `workflow_dispatch` na `main` (head `48f32b0e…`) gerou a execução **46443642620**, concluída com `success`; o JSON da sonda foi lido do log do job: `status` `no_change_observed_on_single_page`, `publication_candidate` falso, `download_links_text_count` 3 (os mesmos 3 itens da leitura do E61), `writes` falso, `normative_revision_verified` falso.
- **A sonda detecta mudança, não só confirma calma:** nas execuções agendadas de **25/11 (45707094944) e 28/11 (46184903964)** o JSON diz `needs_manual_review` com `publication_candidate` verdadeiro, e a execução termina em `failure` por desenho do workflow (código 2 vira `exit 1` para chamar revisão humana). Em 29/11 (46307378750) e hoje, `no_change_observed_on_single_page`.
- **Mudança observada registrada, não presumida:** as falhas de 25 a 28/11 coincidem com a publicação da retificação nº 168 (17/11) e do nº 171 (25/11) que o E61 e o E72 trataram; esta sonda **não** examina o conteúdo dos PDFs.

## Limites
- **Uma página só** (a listagem do concurso na FAPEC): não prova ausência de retificação em outras fontes (UFMS, Boletim, DOU) e não verifica bytes de PDF.
- **Inferência minha, não lida do código:** o retorno a `success` em 29/11 se deve à linha de base de três itens registrada naquele dia. Os logs de 26 e 27/11 não foram lidos (só a conclusão `failure`).
- n = 1 disparo manual. O cron diário (12:17 UTC) continua; falha dele é um aviso para você, não uma conclusão.
