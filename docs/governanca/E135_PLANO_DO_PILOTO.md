# E135 — Plano do piloto como instrumento de auditoria (06/12/2026)

**Registro de engenharia, não contrato.** Base: `E133` (roteiro), `E134` (auditoria), `S11` (ciclo), `scripts/termux/piloto.sh`, `scripts/piloto_preflight.py`, `scripts/piloto_relatorio.py`. Meta dele: o piloto revela o que só está documentado e o que já funciona, e cada lacuna vira tarefa, sem perder insumo. Tarefa de execução: `PIL-02` (fila).

## Regra da ponte (pedido dele, 06/12/2026)
O piloto só conclui "ciclo conferido" se a Zapia intermediar estudante, agentes e plataformas em cada elo. O `piloto.sh` roda o gate da ponte no passo 5 e termina com código 2 (e sem a frase de ciclo conferido) quando qualquer elo é GAP, quando falta o manifesto ou o clone do `entrada`, ou quando a volta não tem entrega `ent-NNNN` aceita pelo canal ENTR (a Zapia não copiou a entrada para a fila). Isso é o piloto revelando a lacuna, não uma falha do piloto; a mecânica da volta é o canal ENTR (HOOK-ENTR, PR #279) e o hook ENTR é colado por ele.

## Decisões dele de 06/12/2026 (pergunta automatizada)
1. **Sem dados sintéticos no piloto:** ele estuda e fornece o **resultado efetivo**. Não haverá mensagem sintética do Coach (IDA), rodada de Notebook de teste (GEMINI) nem resultado fictício (VOLTA). Os testes do repositório continuam sintéticos; o piloto não.
2. **Consequência para a ponte:** IDA só vale com uma notificação REAL do Coach sobre o estudo real dele; GEMINI só vale com uma rodada N1X sobre o assunto do caderno real dele (a `n1u` de 05/12 fica como evidência histórica, não do ciclo); VOLTA só vale com o resultado real entregue pela Zapia.
3. **Ordem:** estudar já e fechar a ponte em paralelo: VOLTA, depois IDA, depois `PIL-07`. A mecânica da volta pela Zapia (como ela recebe o resultado e o grava na fila) **ficou em aberto**: a opção recomendada (hook fixo por pedido, com eco do hash) ainda não foi aprovada por ele.

## Regras do piloto
1. **Um caderno real, um evento de recomendação e um de resultado**, janela de até 24 h, só a flag do fluxo. `personal_results_writes_enabled` fica `false`.
2. **Cada etapa registra três coisas:** o que foi *observado* (comando, código de saída, hash), o que *provou* e o que *continua desconhecido*. Relato dele vale como **RELATADA**, nunca como prova independente.
3. **Resultado por item auditado (E134):** `PASS` (rodou no real e foi conferido por código ou leitura de volta), `PARCIAL` (rodou com limite) ou `GAP` (não rodou, falhou ou só existe no texto).
4. **Todo GAP vira tarefa na fila no mesmo dia** (`PIL-*` ou item `PP-*`) e o item muda de estado em `config/piloto_auditoria.json` só com a evidência da etapa. O gate `scripts/auditoria_piloto.py --check` recusa item não provado sem tarefa na fila.
5. **Parar na hora (vermelho):** dado pessoal em repositório público, flag pública `true`, token exposto, janela acima de 24 h, escrita sem leitura de volta declarada como feita.

## Matriz de observação (etapa -> itens da auditoria -> critério)
| Etapa | Quem age | Itens que ela revela | Critério PASS | Se falhar |
|---|---|---|---|---|
| Pré-voo | ele, depois a sessão | PIPE-01, ZAP-01 | tokens `CONFERE`, sonda sem divergência, `piloto_preflight --modo abertura` verde | corrigir antes de abrir a janela; nada é gravado |
| F1 Iniciar | ele diz "Iniciar estudos" à Zapia (hoje sem efeito, TUT-04) | TUT-01, TUT-04 | registrar o que a Zapia responde e se o Tutor foi acionado; **o esperado hoje é GAP** (não há comando nem evento) | confirma a necessidade de `PIL-03` |
| F2 Recomendar | Tutor propõe o caderno; ele escolhe | TUT-02, TEC-01 | caderno com id, filtros, quantidade e justificativa, sem prometer questões; lista de cadernos do TEC lida pelo canal (`eng-0035`) | tarefa `PIL-02` registra o desvio |
| F3 Resolver | ele, no TEC | (ato humano) | relato dele de que resolveu um caderno real | sem prova possível; só relato |
| F4 Devolver | ele grava `~/piloto/dados.json` e roda `piloto.sh` | PIPE-02, TEC-01, TEC-02, TEC-03 | `piloto_entrada.py` aceita; leitura do desempenho real **não** é testada (TEC-02 segue GAP por decisão) | `PIL-06` |
| F5 Validar | portão e gp1 | TUT-03 | convenção explícita, totais coerentes, recusa de inconsistência | `PIL-02` |
| F6 Registrar | fluxo promove 2 eventos | PIPE-01 | `dados` ganha exatamente 2 eventos, recibo, leitura de volta com hash e envelope | PENDENTE, nunca "registrado"; fechar a janela |
| F7 Reavaliar | gerador de projeção | PIPE-03 | projeção gerada sobre os 2 eventos reais passa em `check_projection`; **nenhuma sessão a lê** (GAP até a C6) | `PIL-04` |
| F8 Revisar | Tutor pede ao Notebook pela Zapia | GEM-01, GEM-02, COA-03, COA-04 | prompt validado por código, resposta com fonte conferida; **treino adversarial não existe** (GAP) | `PIL-07` |
| F9 Acompanhar | Coach e Zapia | ZAP-02, ZAP-03, COA-01, COA-02 | observar se alguma mensagem do Coach chegou ao app e se o disparo foi automático; **esperado hoje: GAP** | `PIL-04` e `PIL-05` |
| Ponte efetiva | `piloto.sh` (passo 5) e a sessão | ZAP-04, PIPE-05, GEMINI e TEC | `python scripts/piloto_ponte.py --entrada ~/ufms-meu-estudo-entrada --manifesto ~/piloto/ponte.json` com os 4 elos sem GAP: GEMINI (registro N1X `PRONTO_PARA_O_TUTOR` e resposta da Zapia com o mesmo hash), TEC (resposta aceita pelo canal e eco do catalogo), IDA (recibo de volta com o hash da promoção) e VOLTA (cada entrega `ent-NNNN` ACEITA por `canal_entrega --conferir`) | **esperado hoje: PONTE_FALHA** (IDA sem `comandos/entregas`; VOLTA só passa depois que ele colar o hook ENTR e a Zapia responder uma entrega real); `PIL-04` e `PIL-02` |
| Fechamento | ele e a sessão | PIPE-04 | janela fechada, fluxo reinstalado, pré-voo de repouso verde, `piloto_relatorio.py` | tarefa corretiva imediata |
| Pós-piloto | sessão | todos | `E136_RESULTADO_DO_PILOTO.md` com cada item `PASS`, `PARCIAL` ou `GAP` e a tarefa de cada GAP | `PIL-02` não fecha sem isso |

## Ordem da fila (determinística, `state/WORKFLOW.json`)
`PIL-00` (este lote) -> `PIL-07` (entregue offline em 07/12/2026: `scripts/treino_adversarial.py`, gerador e validador sintéticos das 6 técnicas; falta ligar ao Coach em sessão real, que é a PIL-05) -> `PIL-02` (piloto; depende de PJ, RT e dos atos dele) -> `PIL-03`, `PIL-04`, `PIL-06` (dependem do piloto) -> `PIL-05` (depende da leitura pelas sessões). Um lote por vez: `PIL-07` é de outra frente (Coach), então só começa depois do merge deste lote.

## O que este plano NÃO faz
Não liga flag, não abre janela, não grava resultado e não substitui a aprovação dele citando PR e head. Não prova eficácia pedagógica.
