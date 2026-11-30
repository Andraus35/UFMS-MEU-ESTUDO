# E84: hooks de sessão validados (hook de perguntas e guard de contexto), 30/11/2026

**Natureza:** entrega do item `HOOKS-SESSAO-VALIDAR` (decisão do proprietário em 30/11/2026: nenhuma frente nova antes de validar os 2 hooks). **Zapia e Notebook não entram aqui.** O que é do Claude Code foi rodado de verdade (`claude` 2.1.332), mas com n pequeno; nada abaixo prova estabilidade.

## Por que "não estavam sendo usados" (verificado)
1. **Pasta de trabalho fora do repositório.** Com dois repositórios anexados (o `entrada` foi anexado às 23:30:57), cada reinício do processo sobe com a pasta `/home/user` (pai comum), o transcript passa para o projeto `-home-user` e o `.claude/settings.json` do repositório **não carrega**. Evidência: `~/.claude/canal_obrigatorio.log` parou às 23:46; `~/.claude/sessions/*.json` registra `cwd: /home/user`. Causa **provável, não provada** (não testei desanexar o `entrada`).
2. **Guard dormente por regra:** o limite é 50% de uma janela de 1M; a sessão estava em ~21% a ~25%. Se a janela real é 1M **não foi verificado** (passamos de 200 mil sem problema).
3. **Desenho:** o hook de perguntas não reconhecia `git -c … commit` nem `git -C … push` como entrega e tratava o feedback de hook como pedido novo do usuário.

## O que foi corrigido (cada item com teste e contraprova; os testes novos falham no código antigo)
| # | Correção | Teste |
|---|---|---|
| 1 | Hook de perguntas: `git` com opções globais (`-c`, `-C`, `--opcao`) antes de `commit`/`push` conta como entrega; `git commit-tree`, `pushd`, `git -c a=b status` não | `tests/test_hook_perguntas.py` (3 novos + 1 contraprova; 3 falham no código antigo) |
| 2 | Hook de perguntas: feedback de hook Stop (`isMeta`) não reinicia o turno | idem |
| 3 | Guard: pasta fora de repositório usa `CLAUDE_PROJECT_DIR` se for repositório; senão **avisa** no `SessionStart` (inclusive `resume`); a config do projeto passa a valer | `tests/test_claude_context_guard.py`, classe `PastaForaDoRepositorioETests` (6 novos; 5 falham no código antigo) |
| 4 | Guard: o fallback não cita feedback de hook como "pedido do usuário" | idem |
| 5 | Plano B: `scripts/hooks_usuario_plano_b.py` gera os hooks de usuário a partir do `.claude/settings.json` (dry-run por padrão, `--apply` com cópia, `--check`, `--uninstall`; só a chave `hooks`) | `tests/test_hooks_usuario_plano_b.py` (11 testes, HOME temporário) |
| 6 | Validador com o `claude` real para os dois hooks | `scripts/validar_hooks_sessao_harness.py`; `tests/test_validar_hooks_sessao_harness.py` (16) |

**Decisão deliberada:** `repo_copy` **não** foi ativado no `.claude/context-guard.json`. O prompt de start pode carregar texto do usuário e o repositório é público; a persistência entre sessões fica no `memory/HANDOFF.md` (regra do projeto).

## Evidência com o `claude` real (processo novo, projeto temporário, código real do repositório)
- **Hook de perguntas** (`E84_EVIDENCIA_PERGUNTAS_20261130.json`): o modelo rodou `git -c user.name=T -c user.email=t@t.t commit` (a forma não reconhecida antes); o hook **bloqueou** pedindo `AskUserQuestion` e o harness **rodou o `Stop` de novo** com `stop_hook_active` verdadeiro (respeitou o bloqueio). O processo ficou esperando a pergunta no modo `-p` e estourou o tempo (240 s), então `num_turns` não existe; o critério foi o segundo `Stop`. **3 execuções reais: 2 falharam por defeito do meu pedido de teste** (o modelo usou `Write` em vez de `Bash`, então não houve commit); a 3ª passou. Ele autorizou até 3 execuções e, depois, uma 4ª só para o guard.
- **Guard** (`E84_EVIDENCIA_GUARD_20261130.json`, 1 execução, limite minúsculo só no projeto temporário): mediu o `usage` do transcript real e **armou** (`pct` 4,9%), bloqueou o `Stop` **2 vezes** (o limite configurado) e o `SessionEnd` deixou o **fallback** (prompt só com o pedido real, sem feedback de hook). O modelo **não selou** o prompt nos 8 turnos.

## Observado ao vivo nesta sessão (plano B)
Com a pasta em `/home/user`, `SessionStart` e `UserPromptSubmit` do canal rodaram (log às 01:15) e, depois do reinício, o guard avisou `pasta de trabalho (/home/user) fora do repositório; o hook usa /home/user/UFMS-MEU-ESTUDO` (item 3 funcionando fora do teste).

## Observado ao vivo depois do fechamento do E84 (30/11/2026, nesta sessão)
- **Guard no limite real:** o estado da sessão (`~/.claude/context-guard/state/<sessão>.json`) registra `pct` 0,5138 (51,4% de uma janela de 1M, cerca de 514 mil tokens), `armed_at` e `sealed: true`. No `UserPromptSubmit` o guard injetou a ordem de preparar a passagem, o comando `seal` aceitou o prompt (`SELADO: …/NEXT_SESSION_PROMPT.md`, `origin=seal`) e o lote estava sem pendência no git. Isso também mostra que a janela da sessão é **de pelo menos ~514 mil tokens** (ela seguiu funcionando); que seja exatamente 1M **segue não verificado**.
- **Prioridade entre hooks:** com o guard armado, o hook de perguntas **cedeu** (a ordem do guard proibia `AskUserQuestion`) e as perguntas foram adiadas para a sessão seguinte; foi o comportamento desenhado (E13), observado numa única vez.
- **Plano B:** o log do canal mostrou `SessionStart` com a pasta `/tmp` e o projeto resolvido para o repositório (`projeto: /home/user/UFMS-MEU-ESTUDO`): o hook de usuário também vale com a pasta fora do repositório e não só em `/home/user`.
- **n = 1.** Não observado: o `Stop` bloqueado pelo guard no limite real, o selo redigido sob bloqueio, e a sessão nova receber o prompt selado.

## NÃO provado
- ~~O limite real de 50% de 1M no guard~~ **OBSERVADO AO VIVO em 30/11/2026** (ver a seção abaixo). Continua não provado: o **bloqueio do `Stop`** no limite real (o prompt foi selado antes do fim do turno, então não bloqueou) e a **entrega do prompt selado a uma sessão nova** (`SessionStart` da sessão seguinte).
- O selo redigido pelo modelo ao vivo e o `SessionStart` entregando o prompt selado a uma sessão nova.
- O hook de perguntas com o `next_task.py` e o `PERGUNTAS.json` reais (o teste usou um stub) e a resposta do modelo à pergunta (modo `-p`).
- n = 1 por hook; o modelo varia o que faz depois de um bloqueio.
- O plano B só vale a partir do reinício do processo; some se o container for reclamado; o guard em modo degradado (pasta fora) tem só o teste do aviso e do `CLAUDE_PROJECT_DIR`.
- Pequeno gap restante: os "fatos do git" do fallback dizem `(sem git)` em repositório sem commit (`rev-parse HEAD` falha); não corrigido.
- Causa da pasta: não testei desanexar o `entrada`.

## Efeito colateral que causei e desfiz (registro honesto)
Ao rodar `scripts/claude_context_guard_install.py --help` para ler as opções, descobri que **esse instalador não tem `--help`: ele instala**. Ele trocou as entradas do plano B por 6 hooks do guard, criou `~/.claude/hooks/` e acrescentou uma permissão `seal*`. Restaurei o backup que ele mesmo criou (idêntico ao plano B autorizado) e removi a pasta e o backup; o `--check` do plano B voltou a dar igual. Para evitar repetir: `claude_context_guard_install.py` aceita só `--uninstall`, `--check` e `--home`; **nunca** rodá-lo para "ver a ajuda".

## Próximo
`CANAL-C5-C6` (só o C6: o N1X abre `RESP eng-NNNN`), depois PP-14, PP-11, PP-17 e PP-10, um PR por vez.
