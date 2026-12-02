# Arquivo dos campos das prioridades dele já feitas do WORKFLOW (01/12/2026, AUD-01)

**Natureza:** arquivo **sem alteração de texto**. Os campos `ato`, `destrava` e `nota` das prioridades **já feitas** (P1 a P10) de `state/WORKFLOW.json` foram encurtados com a marca ` … [arq-20261201]` para abrir folga no START sem subir o limite (decisão dele de 01/12/2026). Cada seção `### <id>#<campo>` traz o texto integral. Leitura nos testes: `tests/fila_helper.py::prioridade_integral`.

### P1#ato

Trazer a resposta da Zapia à Z1 (o prompt já foi enviado por ele em 18/11, com a frase AUTORIZO TEC-EXPORT-1 escrita por ele; rela … [arq-20261130]

### P1#destrava

Mostra se a Zapia alcança o relatório do TEC; define o formato real da … [arq-20261129]

### P2#ato

Decidir se aceita o risco do TEC para 1 pedido por dia (a aceitação registrada cobre só o teste da Z1), depois do resultado da Z1

### P2#destrava

Libera ou descarta a E3, a operação que o Tutor e o Coach usam para pe … [arq-20261129]

### P3#ato

Rodar a C3 no Termux (cria o repositório entrada, confere forks e colaboradores, instala o fluxo com o SHA fixado)

### P3#destrava

Sem a C3 não há fluxo para provar (C5); a persistência e o piloto continuam bloqueados

### P5#ato

Reconfirmar o merge do PR da tarefa ativa (ver `active` em `state/WORKFLOW.json`), citando o PR e o head exato

### P5#destrava

Libera a L2 como PR seguinte e deixa as especificações coerentes com as decisões dele

### P7#ato

Reinstalar o fluxo em entrada com o SHA do merge do E7 (prepara_entrada.sh, etapa 4, frase ATUALIZAR) depois de atualizar o clone na main

### P7#destrava

Sem isso a flag do fluxo continua ligada no SHA fixado antigo e o fechamento da janela da C6 não vale

### P8#ato

Remover ufms-meu-estudo-entrada do Claude GitHub App (https://github.com/apps/claude/installations/select_target); a leitura foi c … [arq-20261130]

### P8#destrava

Fecha a exceção de acesso antes de o piloto trazer resultado real para a fila; nunca valeu para dados

### P8#nota

Relato do proprietário em 19/11/2026 (sem captura): entrada removido do Claude GitHub App; não verificado pelo repositório | 28/11/2026: o `entrada` VOLTOU ao Claude GitHub App por decisão do proprietário, para o despertar por rotina (E54_PROVA_DESPERTAR_ROTINA.md); a P8 não vale enquanto o despertar durar; a revogação é ato dele

### P9#ato

Renovar zapia_dados e zapia token antes do piloto (vencimento relatado em 18/12/2026; aviso de renovação em 04/12/2026, S14-R15); … [arq-20261130]

### P9#destrava

Sem a renovação o piloto esbarra na margem do pré-voo e o hook de entrega final expira em 18/12/2026

### P10#ato

Rodar a n1f (preparar, colocar, hook novo, uma issue SINAL) depois do PP-02 e do PP-03

### P10#nota

n1f rodou (E65) e a n1g pelo N1X (3 de 3 conferidas, n=1); hooks ASK e N1X criados por ele
