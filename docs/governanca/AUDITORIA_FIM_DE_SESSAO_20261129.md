# Auditoria de fim de sessão (29/11/2026): inconsistências, coesão, coerência, documentação legada e persistência

**Natureza:** levantamento pedido pelo proprietário para que a próxima sessão **herde exatamente** as tarefas coerentes com a fila, as pendências e os limites desta sessão. **É leitura e correção do repositório**; não prova nada de Zapia, Notebook ou hooks externos (autorrelato, confiança B). Escopo: PR #235, `state/WORKFLOW.json`, `memory/HANDOFF.md`, E49 a E81, scripts e testes do canal, `.claude/`, `entrada` (leitura).

## Verificações objetivas (comandos rodados nesta sessão)
- **Arquivos protegidos tocados pelo PR:** só `.claude/hooks/canal_obrigatorio.py` e `.claude/settings.json` (E80, por pedido expresso do proprietário). `agents/`, `AGENTS.md`, `PRODUCT.md` e `config/agent_command_schema.json` **intocados**.
- **Segredos:** nenhum token ou chave nos arquivos alterados (só expressões regulares de teste).
- **E-mails pessoais:** o PR **acrescentou 7 ocorrências** em repositório público (`andraus.dev@…` 3, `souza.merchan@…` 4), todas em textos de hook e de prompt (parte funcional). Ver A10.
- **Suíte completa e gates:** verdes no último commit (número no PR). **Não substitui** hooks locais nem revisão humana.
- **Fiação do hook obrigatório:** provada com o `claude` real 2.1.332 (E80, E81, `E80_EVIDENCIA_H2H4_20261129.json`).

## Achados
| # | Gravidade | Achado | Situação |
|---|---|---|---|
| A1 | alta | O hook obrigatório (E80) **não valeu na sessão em que foi criado** (o Claude Code usa o instantâneo de hooks do início) e lia o transcript em vez de `last_assistant_message` | **Corrigido** (campo do evento primeiro; `UserPromptSubmit`; registro de diagnóstico; validador `validar_hooks_harness.py`). **H3 (R1 ao vivo) segue não observado** → item `CANAL-H3-OBSERVAR` |
| A2 | alta | O texto do hook N1X exigia `hash_corpo` "nos dois arquivos", mas o comando em `validados/` não o tem; a 1ª execução parou por isso | **Corrigido** (E78) com teste de regressão contra o kit real |
| A3 | média | O validador do canal ENG recusou a `eng-0016` por falso positivo de telefone dentro de um UUID de caderno | **Corrigido** (`tem_telefone`, 2 testes). A mudança veio **depois** da recusa, com a evidência mascarada: registrada aqui |
| A4 | média | `PERMITIDOS_ESCRITA` incoerente com o fluxo N1X: a Zapia não podia gravar `comandos/respostas/` e o orquestrador não podia gravar o kit (`validados/`, `recibos/`, `fontes/`) | **Corrigido** com teste por papel |
| A5 | média | `caminhos_fora` comparava só o prefixo: `comandos/respostas/../../AGENTS.md` passaria na auditoria | **Corrigido** (caminho não normalizado nunca vale; teste para 4 papéis e 7 formas) |
| A6 | média | `WORKFLOW.active.scope` e o título e o corpo do PR #235 diziam "sem tocar `.claude/`" e "operação `n1_executar` na lista fechada": **falso** | **Corrigido** no escopo e no PR |
| A7 | média | A fila não tinha as tarefas da próxima sessão (H3, C5, C6); P10 constava pendente; PP-11, PP-14 e PP-17 constavam bloqueados apesar de aprovados; a **ordem decidida pelo proprietário** só estava na conversa | **Corrigido**: `CANAL-H3-OBSERVAR`, `CANAL-C5-C6`; PP-14 livre; PP-11, PP-17 e PP-10 sequenciados no bloqueio; P10 feito; `next_task` agora devolve `CANAL-H3-OBSERVAR` e, depois, `CANAL-C5-C6` e `PP-14` (teste simula a sequência) |
| A8 | média | `HANDOFF.md`: cabeçalho legado (`PR #234`, `main = 1e14d50`), pendências vencidas (P10 n1f, "aprovar a nº 168") | **Reescrito** o ponteiro, dentro do limite de 4500 |
| A9 | média | `CAPACIDADES_ZAPIA_VERIFICADAS.md` (lido em todo START) **sem** o inventário dos hooks, o consumo de `{{…}}`, a ausência de memória da Zapia e o limite de colagem | **Acrescentado** ao resumo do START |
| A10 | média (privacidade) | Os e-mails pessoais aumentaram no repositório público; parte é **funcional** (a conta Google do Notebook e a conta do Gmail aparecem no texto dos hooks) | **NÃO corrigido**: vai para o escopo do `PP-14`. **Decisão dele (29/11/2026): mascarar só o decorativo**; os textos funcionais dos hooks ficam, numa lista de exceções documentada (mudá-los exigiria nova colagem na Zapia) |
| A11 | baixa | Documentação legada falsa: E63, E64 (diziam que o hook "não rodou na Zapia"), E78, E79 (diziam que o hook não existe), E65 (próximo passo superado), E57 (lista de pendências de 28/11) | **Corrigidos ou rotulados como legado** |
| A12 | média | Texto gravado do hook ASK diverge do validado (3565 contra 3604; o marcador `{{credential:…}}` foi consumido). O hook ENG v14 também usa esse marcador | **Decisão dele (29/11/2026): manter o ASK como está** (divergência conhecida). **Não verificado** o tamanho gravado do ENG hoje |
| A13 | baixa | Duas rotas de conferência da rodada N1: `prova_n1.sh conferir` (shell) e `canal_n1x.py --conferir-rodada` (Python, com `comando_integro` e kit persistido). A primeira **não confere a integridade do comando** | **NÃO corrigido**; candidato dentro do `CANAL-C5-C6` |
| A14 | baixa | `memory/PERGUNTAS.json` estava desatualizado (último registro com `#234` e `e0dc512`) | **Registrado** com o estado de fim de sessão |
| A15 | baixa | Dívida de testes: a fila é fixada por listas exatas em **seis** arquivos (`test_e46`, `test_e52`, `test_retomada`, `test_fila_ponte`, `test_owner_priorities`, `test_spec_s22`); toda mudança de fila exige tocar vários | **NÃO corrigido**; recomendação: um auxiliar único de fila para os testes |
| A16 | info | Os kits `n1b` a `n1e` não têm `meta.json` persistido (`sem_meta_persistida`); o nonce impede refazê-los | Limitação aceita; `n1f` e `n1g` estão persistidos |
| A17 | info | O comando `n1_rodada.sh` (roteiro único para o Termux) foi **descartado** desta branch porque o proprietário não quer mais o Termux; o commit `a14455a` ficou fora da branch | Se quiser, reimplementa-se; não está no repositório |
| A18 | média | Os títulos de itens feitos foram arquivados em `ARQUIVO_TITULOS_WORKFLOW_20261129B.md` (texto integral) para dar folga ao limite de 64 KiB; 6 títulos que testes leem (E1, E2, E3, HOOK2, L2 e S22) foram **mantidos** | Teste confere que todo título encurtado tem o texto integral no arquivo e que só se arquiva item já entregue |

## Decisões desta sessão tomadas **sem pedido explícito** (para o proprietário avaliar)
1. Reenviei campainhas (ASK `eng-0018`, N1X `n1g-fonte`) depois do relato de criação ou atualização do hook, apesar de ter dito que esperaria o "reenviar".
2. Mudei o validador do canal depois de ver uma recusa (A3).
3. Escrevi diretamente na `main` do `entrada` (kit, pedidos, registros) com o anexo de escrita que ele concedeu "temporariamente"; **a revogação é ato dele**.
4. Reformulei o escopo ativo do WORKFLOW e atualizei o título e o corpo do PR para refletir o que o PR contém.

## O que a próxima sessão herda (nesta ordem; fila viva em `state/WORKFLOW.json`)
0. **Merge do #235**, só por "Mesclar PR #235 head <sha>" dele, com CI verde no head exato; o recibo entra no primeiro commit da tarefa seguinte, e o PR seguinte só abre depois que a CI da `main` terminar.
1. **`CANAL-H3-OBSERVAR` (E82):** confirmar, dentro da sessão nova, a linha `[E80 canal-obrigatorio ATIVO]` no contexto e as linhas em `~/.claude/canal_obrigatorio.log`; observar o R1 ao vivo. Se não aparecer: rodar `python scripts/validar_hooks_harness.py --executar` e comparar.
2. **`CANAL-C5-C6` (E83):** prompt emitido pelo Tutor (subagente) passando por validador e caixa, pelo N1X, até o relatório do Tutor e a entrada do Coach (C5); despertar pelo `RESP` do N1X (C6: **decisão dele em 29/11/2026: o N1X abre `RESP eng-NNNN`**, sem mexer na rotina da web; muda o texto do hook N1X e pede uma atualização curta do hook `6894e510`).
3. **`PP-14`** (mascarar e-mails, livre), depois **`PP-11`** (retificação nº 168, escreve em `edital/`), **`PP-17`** (toca `.claude/`) e **`PP-10`** (adversariais), um PR por vez, na ordem que ele aprovou.
4. **Atos dele:** revogar o anexo do `entrada`; P11 leitura do TEC; P12 janela do piloto; PP-01 (rótulo formal da n1e, Termux); limpar os cadernos descartáveis; a atualização curta do hook N1X (C6). **Já decidido por ele:** manter o ASK; N1X abre `RESP eng-NNNN`; PP-14 só decorativo.

## Limites que continuam (nada disto está provado)
- **A ponte Tutor → Zapia → Gemini → Coach:** n = 1 por prompt; o G4 exige n ≥ 20; fidelidade pedagógica sem medida; prompt emitido pelo Tutor ponta a ponta (C5) não validado.
- **Hook obrigatório:** H2 e H4 provados em processo novo; **não vale na sessão em que foi criado**; a R2 é heurística de frases.
- **Zapia:** não lembra de execuções, inventa códigos de parada, pode citar o id errado; ativação por e-mail do GitHub pode perder disparos (2 de 6, antes).
- **O canal só funciona com o `entrada` anexado** (clone local, sem prova do HEAD remoto).
- **Despertar do orquestrador pelo N1X (C6):** não provado.
