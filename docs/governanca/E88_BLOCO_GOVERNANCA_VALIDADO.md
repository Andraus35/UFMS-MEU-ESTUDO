# E88: bloco 4 (Governança e Privacidade do repositório público) validado inteiro, 30/11/2026

**Natureza:** entrega de VALIDAÇÃO do bloco `B4-GOVERNANCA-PRIVACIDADE` de `state/BLOCOS.json` (decisão do proprietário de 30/11/2026: 5 blocos validados inteiros; gates aprovados por ele na mesma data). O bloco só vale como validado com esta entrega **e** com evidência em cada gate. **Não é homologação do harness** (RM-00 segue `implementado_nao_homologado`); valida que as quatro peças do bloco existem, têm teste com contraprova e têm a evidência que cada gate pede. Lote: PR #240, quatro micro tarefas, uma por vez, na ordem em que entraram.

## Gate por gate
| Gate | Item | Entrega | Evidência | CI do head da entrega |
|---|---|---|---|---|
| **G4.4** o fechamento só sela depois de auditoria por código, com contraprova e rodada no `claude` real | `PASSAGEM-AUDITORIA` | `E90_PASSAGEM_AUDITORIA.md`, `scripts/passagem_auditoria.py`, `seal_gates` e `entregar_prompt_no_chat` no guard | `tests/test_passagem_auditoria.py` (42, cada regra com contraprova); 2 rodadas com o `claude` real (`E90_EVIDENCIA_PASSAGEM_20261130.json`): gate rodou no selo e a **recusa foi observada** com o modelo real | `60517c1`: verde |
| **G4.1** nenhum e-mail pessoal fora de lista FECHADA de exceções, travada por teste com contraprova | `PP-14` | `E74_MASCARAMENTO_DE_EMAILS.md`, `scripts/email_gate.py`, `config/emails_excecoes.json` | `tests/test_email_gate.py` (19): endereço a mais reprova, exceção obsoleta reprova, repositório real passa; 18 ocorrências decorativas mascaradas | `4a06fc2`: verde |
| **G4.2** hook de perguntas e script gravam e leem o mesmo estado, com teste e contraprova, observado no `claude` real | `PP-17` | `E77_ESTADO_DAS_PERGUNTAS.md`, `scripts/estado_perguntas.py` (módulo único), hook e registrador ajustados | `tests/test_estado_perguntas.py` (19) com ida e volta hook e script; 2 rodadas com o `claude` real (`E77_EVIDENCIA_PERGUNTAS_20261130.json`): registrado pelo script, **não repetiu**; sem registro, **bloqueou** | `3f1bbae`: verde (run de validação) |
| **G4.3** proteção da `main`, CODEOWNERS e secret scanning conferidos no GitHub, com data e leitura de volta; o que só ele alcança fica como autorrelato dele | `PP-16` | `E76_PROTECOES_DO_REPOSITORIO.md`, `E76_LEITURA_20261130.json`, `scripts/protecoes_repo.py` | leitura de volta pela API do GitHub em 30/11/2026 às 11:55Z; `tests/test_protecoes_repo.py` (12); política mínima passa; **3 lacunas listadas, não escondidas** | CI do head final (ver HANDOFF) |

## O que o bloco NÃO prova (limites)
- **G4.4:** o Stop bloqueado por falta de **entrega no chat** só tem prova sintética; nas duas rodadas reais o modelo colou o prompt no mesmo turno do selo. A auditoria não prova que o registro de pendências seja **verdadeiro ou completo**. O limite real de 50% de contexto e a entrega a uma sessão nova seguem não observados (E84).
- **G4.1:** o endereço **continua no histórico do git** (e em clones e caches) e nas 12 exceções funcionais (custo aceito por ele em 29/11); a detecção cobre só provedores de consumo conhecidos.
- **G4.2:** as rodadas reais usam um `next_task.py` fixo; a resposta do **modelo** à pergunta não foi observada (`-p` não tem quem responda ao `AskUserQuestion`); n = 1 por modo.
- **G4.3:** é a leitura **de uma data**; nenhuma CI a repete; permissões de Actions e a política de PR de fork **não foram lidas** (proxy). A revisão de Code Owners **não é exigida**, nenhuma aprovação de PR é exigida e o Dependabot de segurança está desligado: são **decisões dele**, não correções minhas.
- O bloco não valida a Ponte, o Ciclo Real, a fonte do edital nem a qualidade adversarial (blocos 1, 2, 3 e 5).

## Decisões e atos que sobram para ele (nenhum valor foi inventado)
1. **Code Owners:** ligar ou não a exigência (a **inferência** de que travaria o merge de um mantenedor único não foi testada).
2. **Dependabot de segurança** e **aprovações de PR:** ligar ou deixar.
3. **Histórico do git com o e-mail:** reescrever é destrutivo; **não** foi proposto.
4. **Merge do #240:** só por pedido expresso dele citando PR e head, com CI verde nesse head; o atalho "Mesclar" vale (um único PR aberto e fora da janela do piloto).
5. Atos antigos que continuam dele: revogar o anexo do `entrada`, P11, P12, PP-01, limiares da Ponte e PP-05.
