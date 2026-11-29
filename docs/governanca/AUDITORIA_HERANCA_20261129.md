# Auditoria de herança da sessão de 29/11/2026

**Natureza:** fotografia de **conformidade, coerência, coesão, atualização e persistência**, no head `8d2b452` do PR #233 (base `main` `49ee65d`). É **leitura**: o que foi corrigido está dito abaixo; o resto é achado para decisão. **Não prova** a ponte nem a implantação de nada externo.

## Conforme (verificado por comando nesta sessão)
- **Git:** local = remoto (`8d2b452`), sem alteração não commitada; `main` `49ee65d`; um só PR aberto (#233).
- **Gates:** bootstrap de engenharia (6 arquivos), `roadmap_gate`, `before_write`, `write_policy`, `single_flow_gate`, `governance_sync_gate`, `product_gate`, `validate_fontes_oficiais` e o broker read-only passaram.
- **Coerência dos estados:** WORKFLOW, ROADMAP, HANDOFF e STATUS dizem o mesmo (último merge #232 `49ee65d`; ativa RM-09 / #233); `CURRENT.json` em E0, zero eventos; fila PP-01 a PP-12 validada por teste com 7 contraprovas.
- **Contrato:** nenhum caminho protegido (`agents/`, `AGENTS.md`, `PRODUCT.md`, `.claude/`) alterado na sessão; commits da branch sem `(#N)` no assunto e todos com `Co-Authored-By`; nenhum token ou chave no repositório (varredura local).
- **Testes:** suíte completa 2973 passaram, 1 pulado, 0 falhas; limites do START respeitados (WORKFLOW 65327 de 65536 bytes; ponteiro do E52 antes de 4500 caracteres no HANDOFF).
- **Persistência:** respostas das perguntas em `memory/PERGUNTAS.json`; P9, hooks, issue #36, diagnóstico do Salvar, E60 e E61 registrados com a confiança certa.

## Achados
| # | Gravidade | Achado | Situação |
|---|---|---|---|
| A1 | média | E60 dizia que a Zapia não desativa o hook e mandava confirmar; o HANDOFF já tinha o estado real (desabilitado) | **Corrigido** (nota no E60) |
| A2 | média | `main` ficou **vermelha** no run 2567 (`42d2391`): o gate de PR único achou o #232, aberto por esta sessão antes de a CI do merge terminar; o run seguinte voltou a verde | **Registrado** como armadilha no HANDOFF; processo, não código |
| A3 | **alta p/ herança** | Os scripts do Termux criados no chat (`pedido_hook.sh`, `partes_hook.sh`, `diag_salvar.sh`) **não estão no repositório**, sem teste; a próxima sessão não os tem. O `patch_partes.py` no Termux está obsoleto | **Na fila: PP-13** (versionar com testes, junto do hook v7) |
| A4 | média | `state/WORKFLOW.json` com 209 bytes de folga; a próxima adição à fila exigia arquivar títulos | **Corrigido**: 30 títulos de itens feitos arquivados sem alteração em `ARQUIVO_TITULOS_WORKFLOW_20261129.md`; folga de 622 bytes depois dos itens PP-13 a PP-17; arquivar de novo antes da próxima adição |
| A5 | média (privacidade) | E-mails pessoais completos em 6 arquivos de um repositório **público** (`andraus.dev@…` 12 vezes, `souza.merchan@…` 7); o hook e o canal de engenharia usam a conta por função | **Na fila: PP-14** (decisão do proprietário); nada alterado |
| A6 | baixa | O campo `estado` de entradas de `PERGUNTAS.json` grava "próximo item: None" quando a fila estava vazia no momento do registro | **Na fila: PP-17**: não é barato, porque o hook `.claude/hooks/perguntas_boas_praticas.py` monta a mesma string e mexer nele exige aprovação expressa |
| A7 | média | A sonda FAPEC só está provada por execução manual local; o último run **agendado** (nº 23, 28/11) falhou e não há run de 29/11 | **Na fila: PP-15** (próximo cron ou `workflow_dispatch`, com o pedido do proprietário) |
| A8 | baixa | O ROADMAP não cita o E60, o E61 nem a fila PP (HANDOFF e WORKFLOW citam) | Aceito: a fila vive no WORKFLOW |
| A9 | média | `AGENTS.md` só é carregado quando o diretório de trabalho é o do repositório; o anexo do `entrada` continua concedido à sessão (clone local de leitura, efêmero) | **Ato do proprietário**: revogar o anexo |

## O que NÃO foi verificado
Varredura de segredos no GitHub, proteção da `main` e `CODEOWNERS` efetivos (**fila: PP-16**), a CI do head `8d2b452`, o Zapia, o Notebook e os hooks reais (tudo autorrelato), a sonda agendada e o texto inteiro do hook gravado na Zapia.
