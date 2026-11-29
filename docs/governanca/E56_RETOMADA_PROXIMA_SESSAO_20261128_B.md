# E56: ponto de retomada no fim da sessão de 28/11/2026 (leia depois do START; é onde a próxima sessão COMEÇA)

> **SUBSTITUÍDO (29/11/2026):** o estado vivo está no bloco PONTO DE RETOMADA de `memory/HANDOFF.md` e em `state/WORKFLOW.json`. Este texto descreve o fim do dia 28/11 **antes** da n1d: "próximo item `N1-RODADA-4`", "rodar a n1d" e "mesclar o #223" já foram cumpridos (a n1d deu `N1_NAO_PROVADO`, ver `E48_N1_RODADA_4.md`; o próximo item é `N1-RODADA-5`).

**Natureza:** registro de **continuidade**, não contrato nem prova. Estado vivo e fonte única: `state/WORKFLOW.json` e `python scripts/next_task.py`. **Substitui** o estado do E52 (§1 a §4 e §6); o resto do E52 (armadilhas, decisões) continua válido. Rode sempre o START (`python scripts/bootstrap.py --mode engineering`, `python scripts/single_flow_gate.py --check`) e **confirme no GitHub** o estado do PR antes de afirmá-lo.

## 0. Por onde começar (nesta ordem)
1. START de engenharia e `python scripts/next_task.py` (diz o ciclo e o próximo item: hoje `N1-RODADA-4`).
2. **O PR #222 já foi MESCLADO** (squash `811440ed8b26eb035059d8023e6bdab0f4758fb3`, CI verde no head `65ec7f8`; pedido dele no chat de 28/11/2026). Conferir no GitHub se o PR de **persistência pós-merge** (#223, draft, só recibo do #222 e ajustes de registro) está aberto: se estiver, perguntar **"Mesclar #223?"** (CI verde no head exato); se já estiver mesclado, o ciclo está fechado.
3. Depois de cada merge: `git fetch origin main <branch>`, `git reset --hard origin/main`, `git merge -s ours origin/<branch>` e push normal (o squash recusa o push direto). O recibo do merge entra no **primeiro commit** do lote seguinte (`python scripts/record_merge_receipt.py ... --apply`, precisa do número do novo PR: abra o PR draft antes).
4. **Rodar a rodada `n1d` com o proprietário** (E48, `docs/governanca/E48_N1_RODADA_4_PREPARO.md`; os atos são dele, no Termux e na Zapia que recebe o Gmail; só depois eu abro **uma** issue `SINAL`, já confirmada por ele). O item só fecha quando o resultado for **conferido por código** (entrega `E48_N1_RODADA_4.md`, ainda inexistente).

5. **Abrir as pendências com perguntas automatizadas:** `docs/governanca/E57_PENDENCIAS_PARA_ABRIR_NA_PROXIMA_SESSAO.md` (blocos A a E: decisões, limites e atos dele; abrir o bloco A primeiro; não repetir o que `memory/PERGUNTAS.json` já registra).

## 1. Onde estamos (28/11/2026)
- `main` tem os PRs **#213 a #222** mesclados; último merge: **#222**, squash `811440ed8b26eb035059d8023e6bdab0f4758fb3`, e antes dele **#221** (`2c1b53db6ddfa11d42350293f91ad7bcc919f77f`), **#220** (`1f53718ba704c4356562137543f5a200a03204dd`) e **#219** (`4368e00d31f8917f6ed9b3c8dd2867d4759b4b6e`). Ciclo ativo: **#223** (persistência pós-merge, draft).
- Entregas do dia: hook de perguntas que **persiste** o estado e as respostas (`memory/PERGUNTAS.json`, `scripts/registrar_perguntas.py`) com fallback do transcript corrigido; **canal de engenharia provado** (`notebook_listar`, `tec_listar_cadernos`, `tec_estrutura_caderno`, passo 5); hook ENG **v14** (3927 caracteres) na Zapia; sinônimo `items` no validador; **rotina de despertar** criada e provada em 4 execuções (`E54_PROVA_DESPERTAR_ROTINA.md`); **emenda E54 da S6-R6** (Issues no `zapia token`) e perfil `privado_issues` (padrão issue #12; **sonda real CONFERE**, 28/11 13:08); **resumo do canal no START do broker** (`--entrada`, E55) e rodada Tutor–Coach sintética com subagentes reais (a saída do Coach foi recusada por `REFS`); filtro de CPF ignora **hash hexadecimal inteiro** (`FILTRO-HASH-CPF`, E56_FILTRO_CPF_EM_HASHES; 0 falsos positivos em 20.000 hashes); `state/WORKFLOW.json` arquivado (59,6 KB); **N1-RODADA-4, só o preparo** (#222, **mesclado**): hook do Notebook **v4** (conta, código por etapa, critério de fonte), `N1_PREFIXO` no roteiro.
- Fila: próximo item liberado `N1-RODADA-4`; bloqueados por ele: `PJ`, `ZAPIA-LIGAR`, `S22-PROVA-MIN` (precisa da frase "Criar a tarefa S22" e de um horário); `RM-08` segue bloqueado (piloto, persistência provada, reauditoria). Estado de estudo: E0, zero eventos; resultados pessoais **desligados**.

## 2. Como o canal funciona hoje
1. Orquestrador grava `pedidos/eng-NNNN.json` no `entrada` (`canal_engenharia.montar_pedido`) e abre a issue `ENG eng-NNNN`. **A 1ª issue às vezes não acorda o hook (2 de 6)**: regra de trabalho: sem resposta em ~5 minutos, **reabra outra issue com o mesmo título** (a idempotência do passo 1 evita resposta dupla).
2. Hook de Gmail (`9f622bbf`) → a Zapia opera TEC ou Notebook, grava `respostas/` e abre `RESP eng-NNNN` (2 a 5 minutos; pode escrever `items`, aceito).
3. A rotina de despertar (gatilho GitHub "Issue: Aberto" no `entrada`, **filtro Autor = Andraus35**, ambiente Default, sem conectores, prompt `config/rotina_despertar_prompt.txt`, SHA-256 `666d66c7…dda7`) grava `registro/` em **branch `claude/adoring-turing-*`**; o orquestrador **confere por código** (`python scripts/canal_engenharia.py --entrada <clone> --conferir eng-NNNN`) e grava o `registro/` na `main` do `entrada`.
- `add_repo` do `entrada` (`access: push`) e clone `--depth 1` em `/home/user/ufms-meu-estudo-entrada` **se repetem em sessão nova**; grave só em `comandos/engenharia/`. **Revogar o anexo é ato do proprietário** (revogue ao fim do lote). Issues `ENG`/`RESP` (de #12 em diante): **não fechar nem comentar** com o hook vivo; ao encerrar o canal, desligue o hook e feche em lote. Os 4 branches `claude/adoring-turing-*` **foram excluídos** por ele pelo navegador (a exclusão por este ambiente é recusada); novos branches da rotina vão reaparecer.
- Hook ENG (v14) na Zapia que recebe o Gmail `souza.merchan`; texto gerado por `python scripts/canal_engenharia.py --entrada . --prompt-hook` (**≤ 3950** caracteres, só ASCII). A Zapia diz "sem diferenças" **sem conferir**: compare tamanho e trechos. Token da Zapia (`github_ufms_repo_token`): fine-grained, só `entrada`, Contents e Issues em escrita, **validade 31/07/2027**.

## 2b. Decisões do proprietário de 28/11/2026 (não reabrir; origem: o chat desta sessão)
1. **Hook de perguntas, opção B:** persistir estado e respostas no repositório (`memory/PERGUNTAS.json`).
2. **Excluir a parada por login do TEC** no hook ENG (captcha e bloqueio seguem parando, `BLOQUEIO`); endurecer a pontuação do texto do hook; **aceitar `items` como único sinônimo** de `itens` no validador.
3. **Emenda E54 da S6-R6** aprovada (Issues em escrita no `zapia token`, só no `entrada`, só para abrir `RESP`); sonda real CONFERE.
4. **Despertar por rotina** (caminho D): rotina criada por ele na web (gatilho GitHub, filtro Autor = Andraus35, ambiente Default, sem conectores, **sem** agendamento diário); a rotina **grava em branch `claude/…`** (manter); o `entrada` **voltou ao App Claude** (supera a P8); **não aceitar o pedido de permissões novo sem ler**.
5. **Reenvio** da issue `ENG` após ~5 minutos; comparar o texto salvo da Zapia por tamanho e trechos; issues `ENG`/`RESP` **mantidas abertas** até o fim do canal; anexo do `entrada` **mantido até o fim do lote** e revogado por ele.
6. **`FILTRO-HASH-CPF`:** isentar hash hexadecimal inteiro (feito, #221); perfil `privado_issues` com issue padrão #12 (feito).
7. **RODADA-NO-START** (broker com resumo do canal; rodada Tutor–Coach sintética com subagentes reais) aprovada e mesclada (#219); próxima frente **N1-RODADA-4** (preparo no #222) com **uma** issue `SINAL` já confirmada por ele.
8. Branches `claude/adoring-turing-*` do `entrada`: **excluídos por ele** pelo navegador.

## 3. Pendências do proprietário
1. **Revisar o "Review request" pendente do App Claude** (nas configurações do GitHub) e contar o que ele pede **antes de aceitar**; o App no `entrada` está lá por decisão dele (despertar) e **supera a P8**.
2. Rodar a rodada `n1d` (E48 §"Como rodar"): o #222 **já está na `main`**, então `git pull --ff-only origin main` no Termux basta.
3. Revogar o anexo do `entrada` ao fim; PJ, RM-08 e `S22-PROVA-MIN` seguem dele.

## 4. Ordem das tarefas (uma por vez, merge antes de mudar de frente)
1. (feito: #222 mesclado; só falta mesclar o #223 de persistência) → 2. rodar e conferir a `n1d` (fecha `N1-RODADA-4`) → 3. se a Zapia travar, voltar a diagnóstico do N1 (E47, E48) → 4. `RODADA-NO-START` evoluir: gravar a rodada Tutor–Coach no `entrada` com subagentes reais (hoje só sintética) → 5. `ZAPIA-LIGAR`, PJ e RM-08 só com os atos dele.

## 5. Armadilhas
- `state/WORKFLOW.json` ~59,6 KB (limite 64 KiB); HANDOFF ~57,8 KB (orçamento 60 KiB): arquive antes de crescer.
- `.claude/hooks/`, `scripts/agent_entrypoint.py`, `scripts/agent_commands.py` e a S6 pedem aprovação expressa do texto; lote não mistura frentes; um PR draft por vez.
- Um subagente real tende a devolver campos extras; a recusa em código é o que protege. A sonda do token com 404 pode ser **issue inexistente** (use `ISSUE=<n>` que exista).
- O hook de perguntas do fim do turno pede commit e push de árvore suja: deixe a árvore limpa antes de encerrar.
- **Roteiros do Termux versionados:** `scripts/termux/verifica_token.sh` (perfil `privado_issues`), `scripts/termux/sonda_zapia_issues.sh` (atualiza o clone e roda a sonda com `ISSUE=12`) e `scripts/termux/prova_n1.sh` (`N1_PREFIXO`).
- **Não provado:** que a Zapia obedeça ao esqueleto do hook (usa `items`), a frequência da ativação perdida, o consumo do cursor `leitura/orquestrador.json`, o despertar do Tutor e do Coach além do registro, a fidelidade da contraprova do Notebook, e tudo o que for autorrelato dela (confiança B).
