# E107 — Inventário das branches remotas e da issue 75 (AUD-04), 05/12/2026

**Registro de engenharia, não contrato.** Lote B6-HIGIENE (PR #266), micro tarefa 2. **Nada foi apagado.** Leitura por `compare main...<branch>` (GitHub API) em 05/12/2026; 108 branches além da `main`, nenhuma protegida.

## Resumo

| Grupo | contida na main (behind) | divergente | à frente |
|---|---|---|---|
| `archive/` | 29 | 15 | 0 |
| `ccr-` | 1 | 30 | 1 |
| `claude/` | 0 | 21 | 0 |
| `outros` | 0 | 11 | 0 |

`behind` = todos os commits já estão na `main` (apagar a branch não perde commit). `diverged` = há commits fora da `main`; **não** prova trabalho perdido (merge por squash ou rebase também gera divergência), mas **não** dá para apagar sem conferir o conteúdo. `ahead` = a branch de trabalho desta sessão (`ccr-d4d7c432-uuwyac`), **não apagar**.

## Candidatas seguras a apagar (contidas na `main`, sem finalidade de arquivo)

- `ccr-eb485ab2-i6bdf9` (única).

## Contidas na `main`, mas com finalidade de arquivo (**não** recomendo apagar)

- 29 branches `archive/pre-saneamento-20261105/*`: criadas de propósito como cópia de segurança antes do saneamento de 05/11/2026; apagá-las desfaz o propósito delas, mesmo estando contidas na `main`.

## Divergentes (não apagar sem conferência)

- `archive/pre-saneamento-20261105/audit--compose-roadmap-document-reconciliation-20261105` (à frente 6, atrás 764)
- `archive/pre-saneamento-20261105/audit--governance-document-reconciliation-20261104` (à frente 4, atrás 784)
- `archive/pre-saneamento-20261105/audit--postcommit-exact-diff-20261105` (à frente 3, atrás 784)
- `archive/pre-saneamento-20261105/audit--trusted-governance-p0-20261104` (à frente 44, atrás 784)
- `archive/pre-saneamento-20261105/automation--fapec-readonly-schedule-20261105` (à frente 1, atrás 784)
- `archive/pre-saneamento-20261105/docs--gp3-personal-mvp-8-20261105` (à frente 6, atrás 334)
- `archive/pre-saneamento-20261105/docs--post-saneamento-governance-20261106` (à frente 15, atrás 332)
- `archive/pre-saneamento-20261105/docs--saneamento-inventario-branches-20261105` (à frente 7, atrás 333)
- `archive/pre-saneamento-20261105/feature--oracle-telegram-calendar-bridge` (à frente 21, atrás 981)
- `archive/pre-saneamento-20261105/fix--api-postcommit-content-bound-20261105` (à frente 11, atrás 784)
- `archive/pre-saneamento-20261105/fix--api-write-draft-pr-preflight-20261105` (à frente 2, atrás 784)
- `archive/pre-saneamento-20261105/security--agent-entrypoint-failclosed-20261104` (à frente 10, atrás 784)
- `archive/pre-saneamento-20261105/security--compose-agent-broker-roadmap-20261105` (à frente 7, atrás 764)
- `archive/pre-saneamento-20261105/spec--ufms-cognitive-gates-gqd-correction-v0-3` (à frente 22, atrás 981)
- `archive/pre-saneamento-20261105/spec--ufms-cognitive-gates-verify-d-20261104` (à frente 1, atrás 981)
- `ccr-2d3cbada-gekgiv` (à frente 24, atrás 163)
- `ccr-4d19ce2c-towj2v` (à frente 2, atrás 205)
- `ccr-8e778ab7-04h3zk` (à frente 31, atrás 146)
- `ccr-15f7bdcf-5197eg` (à frente 54, atrás 120)
- `ccr-59d8ec9a-y3l4xj` (à frente 1, atrás 217)
- `ccr-69ece020-2w19at` (à frente 2, atrás 274)
- `ccr-75ee6cfe-ihyu4e` (à frente 6, atrás 250)
- `ccr-16273bac-c22bid` (à frente 6, atrás 115)
- `ccr-9699853e-b5gizp` (à frente 1, atrás 259)
- `ccr-ae23a584-dzxoku` (à frente 37, atrás 167)
- `ccr-c3-termux` (à frente 1, atrás 244)
- `ccr-c4-caixa-de-comandos` (à frente 7, atrás 249)
- `ccr-c8d1fbc8-sa348u` (à frente 39, atrás 153)
- `ccr-codeowners` (à frente 1, atrás 245)
- `ccr-comandos-runner` (à frente 2, atrás 246)
- `ccr-d0f3862d-toas04` (à frente 29, atrás 198)
- `ccr-d9bf8777-f447e2` (à frente 27, atrás 126)
- `ccr-e1-emenda-product` (à frente 2, atrás 239)
- `ccr-e2-emenda-s5-s4` (à frente 6, atrás 236)
- `ccr-f6ba5d34-22tgo5` (à frente 17, atrás 175)
- `ccr-hook2-entrega-final` (à frente 2, atrás 235)
- `ccr-hook-versionado` (à frente 2, atrás 247)
- `ccr-l1-leitura-offline` (à frente 3, atrás 241)
- `ccr-l2-conversor-desempenho` (à frente 2, atrás 234)
- `ccr-l2-conversor-tec` (à frente 7, atrás 237)
- `ccr-n2-validador-prompt` (à frente 6, atrás 238)
- `ccr-runner-promocao` (à frente 2, atrás 248)
- `ccr-s9-plataformas` (à frente 2, atrás 243)
- `ccr-s10-notebook` (à frente 1, atrás 242)
- `ccr-s10-notebook-tutor` (à frente 4, atrás 240)
- `claude/b1-imc-coach` (à frente 2, atrás 190)
- `claude/b2-manual-guarda` (à frente 3, atrás 189)
- `claude/fila-pendencias-prioridade` (à frente 1, atrás 110)
- `claude/gap-a2-idempotencia-e-esquemas` (à frente 3, atrás 183)
- `claude/gap-a-comandos-e-entrega` (à frente 2, atrás 186)
- `claude/hook-janela-contexto-1m` (à frente 2, atrás 192)
- `claude/hookr2-branch-protegida` (à frente 2, atrás 184)
- `claude/hookr-desarma-abaixo-do-limite` (à frente 2, atrás 187)
- `claude/hooks-entrada-bootstrap-ys0af4` (à frente 25, atrás 103)
- `claude/new-session-qu2ofh` (à frente 36, atrás 131)
- `claude/passagem-auditoria-bloco-4-mgfacd` (à frente 10, atrás 111)
- `claude/pend-01-ponto-de-entrada-gates` (à frente 8, atrás 109)
- `claude/pend-02-retificacao-168` (à frente 3, atrás 108)
- `claude/s18-imc-coach-lote` (à frente 4, atrás 193)
- `claude/s19-zapia-interface` (à frente 8, atrás 191)
- `claude/s20-automacao-ponta-a-ponta` (à frente 3, atrás 188)
- `claude/tutor-coach-zapia-gemini-n1-dbsar3` (à frente 14, atrás 119)
- `claude/ufms-meu-estudo-engineering-14nz4d` (à frente 24, atrás 210)
- `claude/ufms-meu-estudo-lote-b-2mcohs` (à frente 25, atrás 194)
- `claude/ufms-meu-estudo-retomada-nebkkj` (à frente 25, atrás 141)
- `claude/ufms-meu-estudo-rm09-o778z5` (à frente 38, atrás 100)
- `feat/agentes-tutor-coach-20261107` (à frente 4, atrás 285)
- `feat/product-md-20261107` (à frente 10, atrás 286)
- `feat/rm00-sequencia-persistida-20261107` (à frente 2, atrás 281)
- `feat/rm01-evidencia-schedule-20261107` (à frente 2, atrás 291)
- `feat/rm06-gp3-pendentes-20261107` (à frente 2, atrás 287)
- `feat/rm06-simulado-score-20261107` (à frente 2, atrás 290)
- `feat/rm06-simulado-sessao-20261107` (à frente 2, atrás 289)
- `feat/rm08-decisoes-adr013-20261107` (à frente 2, atrás 288)
- `feat/rm09-conector-plataformas-20261107` (à frente 2, atrás 283)
- `feat/rm09-integracoes-acesso-plataformas-20261107` (à frente 1, atrás 284)
- `feat/rm09-pesquisa-obrigatoria-spec-20261107` (à frente 1, atrás 282)

## Issue 75

- Aberta, título "[Zapia -> Claude] Rodada 3: respostas Q37 a QZ e reconsultas", criada em 09/11/2026 por `Andraus35`, 1 comentário. É de uma rodada antiga já absorvida nos registros; **candidata a fechar**, mas só por pedido expresso dele (e sem tocar na issue 36).

## Limites
- Contagens lidas em 05/12/2026; novas branches mudam o total. A conferência de conteúdo das `diverged` (equivalência de blobs com a `main`) **não** foi feita neste lote.
- Apagar branch remota por esta API é ação irreversível e o proxy da sessão pode recusar escrita em refs; só com a lista aprovada por ele.

## Adendo de 05/12/2026: conferência por conteúdo e plano de limpeza

Pedido dele: explicar as branches e executar a melhor prática. Conferi por conteúdo (clone completo; para cada branch divergente, os arquivos que ela alterou contra o ponto de partida foram comparados com a `main`) e cruzei com os PRs (API).

| Grupo | Quantas | Achado | Destino |
|---|---|---|---|
| PR mesclado e nenhum arquivo ausente na `main` (arquivos evoluíram depois, o normal) | 59 | trabalho já na `main`; a divergência é só histórico de squash ou merge | tag de arquivo e apagar |
| `ccr-e2-emenda-s5-s4` (PR #117 mesclado) | 1 | 2 arquivos ausentes (um registro de leitura do TEC de 18/11/2026 e o teste dele), **removidos de propósito** no PR #149 (PLAT-LIB, decisão dele de tirar essas menções) | tag de arquivo e apagar; **não ressuscitar** |
| `ccr-eb485ab2-i6bdf9` | 1 | contida na `main` | tag de arquivo e apagar |
| `ccr-9699853e-b5gizp` (PR #94, **fechado sem merge**) | 1 | **único trabalho que nunca entrou na `main`**: base de conhecimento das plataformas (RAG), 5 arquivos ausentes | **manter**; só tag de arquivo; decisão dele |
| `claude/ufms-meu-estudo-rm09-o778z5` (sem PR; merge de 02/12/2026) | 1 | arquivos presentes na `main` | manter por ora |
| `archive/pre-saneamento-20261105/*` | 44 | cópia de segurança de propósito; 8 delas têm arquivos de propostas que **não** estão na `main` (saneamento de 05/11/2026) | manter |

**Lista a apagar:** `docs/governanca/E107_LISTA_BRANCHES_A_APAGAR.txt` (61). **Script:** `scripts/termux_limpar_branches.sh` (simulação por padrão; `--apagar` cria antes a tag `arquivo/branches/<nome>` no mesmo commit e só então apaga; se a tag falhar, mantém a branch). **Roda com o token dele** (o proxy da sessão do agente recusa escrita em refs). Com a tag, **nada se perde** e a lista de branches fica limpa; as tags não poluem a lista de branches.

**Limites:** a comparação é por arquivo (blob) e não prova equivalência semântica linha a linha; o PR #94 e as `archive/` com arquivos ausentes ficam preservados de propósito.
