# Arquivo de `memory/PENDENCIAS_ABERTAS.md`, B1-PONTE-ORDEM e verificações pelo canal (05/12/2026)

**Texto movido sem alteração pelo lote AUD-02 (adendo de 05/12/2026). Histórico, não estado vigente; o estado está em `E130`, `E131` e `state/WORKFLOW.json`.**

**B1-PONTE-ORDEM (05/12/2026, PR #271; #270 mesclado `d90fd98`):** decisões dele: gatilho do hook recorrente = **assunto `ORDEM`** (ele cria as ordens uma por vez via eu); eu preparo a rotulagem do PP-06; autoriza a leitura do desempenho real no TEC (P11, só leitura); revisar as DEC-FLX restantes (P13); indicar o auditor externo (PEND-05). Entregue: `ponte_ordem.py --mensagens-criar` (3 partes no formato permitido, 5 testes) e `rotular_respostas.py` (só vereditos, 5 testes), com os comandos `hook-recorrente`, `rotular` e `rotulos-resumo` em `termux_atos_b1.sh`. **Atos dele agora:** colar o hook (3 partes) e rotular (18 candidatas). **Dele, sem script:** indicar o auditor externo (nome); responder DEC-FLX-1, 2 e 6.

**Verificações pelo canal (05/12/2026, PR #271):** `eng-0026` (`notebook_listar`) ACEITA (hook ENG vivo, conta correta, 12 cadernos) e `n1v-fonte` (`eng-9017`) CONFERIDA (hook N1X vivo; n=16). O canal não lê nem altera a configuração dos hooks; o hook recorrente `ORDEM` depende da colagem única dele (3 partes).
