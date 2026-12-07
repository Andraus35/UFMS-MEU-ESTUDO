# E133 — Roteiro único para gravar desempenho em armazenamento privado (decisão dele de 06/12/2026)

**Registro de engenharia, não contrato.** Junta, na ordem, os roteiros que já existem (`ROTEIRO_P9_RENOVAR_TOKENS_20261121.md`, `ROTEIRO_PJ_JANELA_PILOTO_20261121.md`, `E5_CONSENTIMENTO_V4_PROPOSTA_20261118.md`, `E128_AUDITORIA_DO_REPO_DE_DADOS_20261205.md`, S7 e S11). **Nada aqui liga flag, abre janela ou grava resultado.** Nenhum token, nome ou e-mail dele vai a este arquivo.

## Duas etapas, não uma
- **Etapa A, piloto (S11):** UM caderno real, UM evento, janela de até 24 h, só a flag do fluxo (`private_flow_promotion_enabled`); a `personal_results_writes_enabled` **fica `false`** (D-24). Prova que o ciclo funciona uma vez.
- **Etapa B, gravação contínua:** PR próprio que liga `personal_results_writes_enabled` (S7-R11), com aprovação expressa e a CI ajustada de propósito. **Só depois** da etapa A verde e de P1 a P9 provados.
Até a etapa B, nenhum resultado individual contínuo é gravado; o plano usa o que ele disser na conversa.

## Já feito (E128, 05/12/2026; leitura)
`ufms-meu-estudo-dados` é privado (P1), forks pela exceção da E129, destino fixo (P2), consentimento v4 no escopo e sem revogação (P3), plano de 59 dias gravado, um evento sintético de 18/11. **Zero resultado individual.**

## Passos (quem, onde, prova)
| # | Passo | Quem | Como | Prova |
|---|---|---|---|---|
| 1 | ~~Fechar forks~~ **dispensado** (E129, 05/12/2026): o GitHub devolve HTTP 422 em repositório pessoal (confirmado de novo por ele em 06/12/2026). Vale a exceção: privado, sem colaboradores nem convites além dele e do app Claude, sem forks | ele só confirma se algo mudou | nada a executar | `piloto_preflight` lê `forks_count`, `colaboradores` e `convites`; com colaborador, convite ou fork a exceção cai |
| 2 | P9: dois tokens novos (**relatado em 06/12/2026: ambos expiram em 2027-07-31**, ~237 dias, acima dos 30 dias da S7-R4; desvio registrado em `memory/PENDENCIAS_ABERTAS.md`) | ele | seguir `ROTEIRO_P9_RENOVAR_TOKENS_20261121.md` (passos 1 a 6); valor só em campo oculto ou formulário seguro | `verifica_token.sh` com `CONFERE`; frase `P9 feita: zapia_dados expira em <data> e zapia token expira em <data>.` |
| 3 | Escolher UM caderno real e resolvê-lo no TEC, anotando total, acertos, erros, não respondidas, data e resultado por tópico | ele | no site do TEC | só relato; o resultado não vai ao chat público nem ao repositório público |
| 4 | Pré-voo de abertura verde | ele coleta leituras, a sessão confere | `bash scripts/termux/coleta_preflight.sh` e `python scripts/piloto_preflight.py --modo abertura --leituras <arquivo.json>` | VERDE (código 0); vermelho para tudo |
| 5 | Aprovar a janela | ele, no chat ou no PR | `Aprovo a janela do piloto: PR #<n>, head <sha completo>.` (o atalho "Mesclar" não vale) | a frase literal |
| 6 | PR de janela: liga só `storage.private_flow_promotion_enabled`, limite de 24 h | sessão abre, ele mescla | `Aprovo o merge do PR #<n>, head <sha completo>.` | CI verde no head |
| 7 | Reinstalar o fluxo no SHA da janela | ele | `bash scripts/termux/ufms.sh atualizar` e `bash scripts/termux/prepara_entrada.sh` (etapa 4, frase `ATUALIZAR`) | pré-voo `--modo pos_janela` verde |
| 8 | Ciclo: gravar `~/piloto/dados.json` (fora do repositório; formato no cabeçalho de `scripts/piloto_entrada.py`) e rodar o piloto dentro da janela | ele | `cd ~/UFMS-MEU-ESTUDO && bash scripts/termux/piloto.sh ~/piloto/dados.json` (digita `PILOTO`; sem token: grava entrada e pedido pelo `gh` dele, a Zapia copia pelo hook ENTR; entrega a recomendação, espera a Zapia e o fluxo, entrega o resultado, confere por leitura de volta sem mostrar números) | evento lido de volta no privado (tipo, escritor, hash); sem leitura de volta fica PENDENTE; relato dele não é prova independente |
| 9 | Fechar a janela | sessão abre o PR, ele mescla | dentro de 24 h ou ao ler o evento | PR de fechamento + reinstalar o fluxo + pré-voo `--modo repouso` verde |
| 10 | Relatório do ciclo | sessão | `python scripts/piloto_relatorio.py` | oito etapas, cada uma PROVADA, RELATADA ou NÃO PROVADA |
| 11 | Etapa B: PR de habilitação da `personal_results_writes_enabled` | sessão propõe, ele decide | S7-R11 e `ci_gate_contract.py` | decisão separada e expressa dele |

## Decisão dele (06/12/2026): sem dados sintéticos
O piloto usa só dados reais dele: o caderno do passo 3, uma rodada N1X sobre o assunto desse caderno e uma notificação real do Coach. Estudar começa já, em paralelo ao fechamento da ponte (E135).

## Ponte efetiva no passo 8 (06/12/2026)
Antes de rodar o `piloto.sh`, prepare `~/piloto/ponte.json` (fora do repositório) com os elos `gemini` (prefixo da rodada N1X), `tec` (pedido `tec_*` aceito) e `ida` (recibo de volta em `comandos/entregas`). O passo 5 do script confere cada elo com `scripts/piloto_ponte.py`. A VOLTA agora passa pelo canal ENTR (HOOK-ENTR): o `piloto.sh` grava a entrada e o pedido `ent-NNNN` pelo `gh` dele, abre a issue de sinal `ENTR ent-NNNN`, a Zapia (hook ENTR) copia o arquivo para `fila/entradas/` e responde com eco, e o script confere com `canal_entrega.py --conferir`; o elo VOLTA só passa com cada entrega ACEITA (`PASS_COM_RESSALVA`: a cópia ser dela é autorrelato B). **Pré-requisito dele:** colar o hook ENTR (3 mensagens por `python scripts/canal_entrega.py --mensagens-criar`); sem o hook a Zapia não responde e o piloto termina com código 2. O clone do `entrada` precisa estar em `PILOTO_ENTRADA_CLONE`.

## O passo 8 não usa prompt para a Zapia
O passo 8 **não usa mais o `zapia token`**: ele grava a entrada e o pedido no `entrada` com o `gh` dele, a Zapia faz a cópia para a fila pelo hook ENTR e o fluxo valida e promove. A única colagem na Zapia é a criação do hook ENTR (E80). O envelope fica `entregue_por: zapia`, mas a autoria real é dele: o relato dele não é prova independente (S6-R7: a origem Tutor não é provada).

## Limites e riscos
- Prazo: a prova é em 17/01/2027. A etapa A pode caber; a etapa B talvez não. Por isso a grade 7/15/30 continua valendo.
- Relato dele não é prova independente. A sessão não lê o repositório privado de dados nem os segredos.
- Em vermelho (dado pessoal em repositório público, flag pública `true`, token exposto, janela acima de 24 h): fechar a janela do mesmo jeito, revogar o token e, se preciso, apagar o repositório privado (S7-R8).

## Validação de ponta a ponta, offline e sintética (06/12/2026, lote PILOTO-ORDEM)
`tests/test_e2e_desempenho_privado.py` liga as peças: números manuais -> `piloto_entrada.py` -> portão de promoção (repositório privado FALSO) -> `gerar_projecao` -> `check_projection` e `conferir_idade`, que é o que o Tutor e o Coach leem.
**Falha real achada e corrigida:** o histórico é listado por CAMINHO (data + hash). Quando a tentativa vinha antes da recomendação no mesmo dia, o portão negava (`ESQUEMA_INVALIDO`) todo evento seguinte e a projeção falhava (`eventos reais inválidos`), apesar de os eventos serem válidos. Correção: `gp1_ingestion.ordem_cronologica` (dependência primeiro, depois data UTC, depois `event_id`), usada pelo portão e pelo gerador. Sem ela, o piloto real teria 50% de chance de falhar na leitura.
**Prova:** 7 testes de ponta a ponta e 7 de ordem, 6 mutantes mortos; promoção idempotente na repetição; flag desligada não grava; consentimento revogado, sem o app Claude ou v3 bloqueia a leitura; evento marcado como teste não entra; projeção sem números nem ids; projeção velha recusada para prazo e só avisa para orientação.
**NÃO prova:** o GitHub real, o fluxo real, a Zapia real nem uma sessão do Tutor ou do Coach lendo a projeção. Hoje nenhuma sessão tem acesso à projeção (S6-R9: a leitura é a C6, PR próprio com aprovação dele). Isso só se valida no piloto e na C6.
