# Fila de pendências por prioridade e criticidade (30/11/2026; lote B-FILA-PENDENCIAS, PR #244)

**Natureza:** planejamento. **Nada foi construído**: cada pendência de `memory/PENDENCIAS_ABERTAS.md` virou item de `state/WORKFLOW.json` (ou já estava lá) e foi ligada a um bloco de `state/BLOCOS.json`. A ordem abaixo é **minha proposta**; ele pode reordenar. O item ativo, a branch e o PR continuam só em `state/WORKFLOW.json`; **uma tarefa por vez**.

## Escalas (sem número inventado)
- **Prioridade:** P0 destrava a segurança ou a verdade do que o estudante recebe; P1 destrava outras frentes ou fecha risco já aceito por ele; P2 fecha lacuna conhecida; P3 higiene.
- **Criticidade** (dano se não for feito): CRITICA = o Tutor pode entregar afirmação falsa ou efeito indevido sem barreira testada; ALTA = informação oficial ou decisão desatualizada, ou frente parada; MEDIA = lacuna medida, sem dano imediato; BAIXA = higiene.

## Itens novos (PEND-xx), em ordem de execução
| Ordem | Item | Prioridade | Criticidade | Bloco | Depende de | Aguarda dele | Origem em PENDENCIAS_ABERTAS |
|---|---|---|---|---|---|---|---|
| 1 | PEND-01 Ponto de entrada dos gates: ligar ao runner, documentos e ressalvas C1, C4, C17, C24 (biblioteca entregue no #245; ver E101) | P0 | CRITICA | B5 | nada | **ato dele (01/12):** gerar e cadastrar as chaves do Corretor e aplicar a ação do `entrada` (E100); horário pela primeira observação do runner | E71: 0 PASS porque os gates não têm chamador; escolha dele de 30/11 |
| 2 | PEND-02 Promover a retificação nº 168 | P0 | ALTA | B3 | nada | nada (aprovou os 8 efeitos em 30/11) | decisão de 30/11; hoje o Tutor só avisa |
| 3 | PEND-04 Roteiro único dos atos dele | P1 | ALTA | B1 | nada | nada | pedido dele (roteiro começando pelo rápido em Settings) |
| 4 | PEND-03 ALERTA-DOC-01 (Boletim e DOU) e bytes dos PDFs da FAPEC | P1 | ALTA | B3 | nada | conferência dos PDFs com a fonte oficial (só a parte dos bytes) | "ALERTA-DOC-01 aberto"; "não provado: PDFs da FAPEC" |
| 5 | PEND-05 G5.2 reauditoria independente | P1 | ALTA | B5 | nada | **auditor externo** | G5.2 sem auditor; bloco 5 só "executado" |
| 6 | PEND-06 Hooks de sessão: observar 55%, Stop, prompt selado, perguntas; fechar gaps do guard | P1 | MEDIA | B4 | nada | nada (observação no uso real, sem rodada paga) | seção 3 (limites) e gaps do guard e do conferidor de citação |
| 7 | PEND-07 Ponte: despertar do RESP, consumo do Coach, n>=20 | P1 | MEDIA | B1 | PONTE-PROVA | atos P11, P12, PP-01, PP-05 | seção 3 (ponte n = 1; E83, E83A) |
| 8 | PEND-08 Implementar C10, C20, C27 com testes | P2 | MEDIA | B5 | nada | decisão sobre o contrato do Tutor (ele escolheu "deixar registrado") | E71: 3 cenários sem teste |
| 9 | PEND-09 Decisões dele: 0 aprovações de PR, `require_extra_approval_for_unattributed_changes`, triagem das issues e branches do `entrada` | P3 | BAIXA | B4 | nada | decisão dele (hoje: manter 0; issues "não agora") | seção 4 (riscos) e E76 |

## Itens que já estavam na fila (não duplicados), por prioridade
| Item | Prioridade | Criticidade | Por quê |
|---|---|---|---|
| PP-12 revogar o anexo do `entrada`, revisar termos e contrato do Tutor | P1 | ALTA | acesso de escrita aberto; só depois da Ponte (decisão dele) |
| PP-01 rótulo formal da n1e (Termux) | P1 | MEDIA | destrava a prova da Ponte |
| PP-05 hook recorrente ou rodadas repetidas, PP-06 rubrica de 30 a 50 respostas, PONTE-PROVA | P1 | MEDIA | n >= 20 do G4 e limiares dele |
| PP-07, PP-08, PP-09, PJ, RT, ZAPIA-LIGAR, S22-PROVA-MIN, CM | P2 | MEDIA | ciclo real e piloto; esperam P11, P12 e P9 dele (o atalho "Mesclar" não vale para a janela) |

## Cobertura: toda pendência registrada tem destino
Decisões e perguntas adiadas (seção 1): limiares da Ponte e PP-05 → PONTE-PROVA/PP-05; promoção da nº 168 → PEND-02; Boletim e DOU → PEND-03; issues do `entrada` → PEND-09. Atos (seção 2): auditor → PEND-05; anexo → PP-12; P11, P12, PP-01 → PP-07/PJ/PP-01; roteiro → PEND-04; pedido "Criar a tarefa S22" → S22-PROVA-MIN. Limites (seção 3): ponte e Coach → PEND-07; guard e hook de perguntas → PEND-06; gaps do guard e do conferidor → PEND-06; PDFs FAPEC → PEND-03. Riscos (seção 4): ruleset e aprovações → PEND-09; e-mail no histórico do git: **aceito por ele, sem item**. Resultado do merge do #243 com Code Owners: registrado no E76 (não é item).

## Limites
Prioridade e criticidade são **julgamento meu** por leitura do registro, não medida; **o WORKFLOW está a poucos bytes do limite do START** (63.536): o próximo item novo exige arquivar mais títulos; B3 e B4 seguem "validados" pela entrega E87 e E88, mas ganharam itens novos abertos (PEND-02, PEND-03, PEND-06, PEND-09).

**Atualização de 01/12/2026:** a biblioteca do PEND-01 foi entregue no #245 (E101); o item **continua aberto e bloqueado** pelo ato dele; o primeiro item livre passou a ser PEND-02 (retificação nº 168), que só abre depois do merge do #245.

**Atualização de 01/12/2026 (lote PEND-02, PR #246):** PEND-02 **entregue** (E92: retificação nº 168 adotada; `ALERTA-DOC-01` segue aberto). Ordem dele para as próximas frentes: **PEND-04** (roteiro único dos atos), depois **PEND-03** (Boletim e DOU, bytes da FAPEC); a ligação do PEND-01 abre quando ele gerar as chaves do Corretor (E100).
