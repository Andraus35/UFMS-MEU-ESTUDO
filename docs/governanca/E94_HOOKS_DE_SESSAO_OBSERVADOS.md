# E94 — Hooks de sessão observados no `claude` real (PEND-06; lote B4-HOOKS-AUDITORIA, PR #249)

**Natureza:** registro de observação de 01/12/2026, sem alterar hooks, guard nem `.claude/`. Fonte: `~/.claude/canal_obrigatorio.log`, `~/.claude/context-guard/state/` e o que apareceu no próprio turno.

## Observado
| Hook | Evidência | Quando |
|---|---|---|
| Aviso do canal E80 no `SessionStart` | texto injetado no início; log com `SessionStart` (`resumo`) | 08:06, 10:34, 10:47, 11:35 e 11:54 UTC |
| `[E80 canal-obrigatorio ATIVO]` em cada prompt | linha injetada em cada pedido; log com `UserPromptSubmit` (`resumo-curto`) | a cada prompt do dia |
| `Stop` do canal (`canal_obrigatorio.py`) | log com `Stop` e `decisao: permite` | 08:07, 11:40 e 11:41 UTC |
| Guard de contexto (`claude_context_guard.py`) | estado em `~/.claude/context-guard/state/<sessão>.json` com `pct` 0,0926 no início e 0,2304 às 12:01 UTC; limite 0,55 | 08:06 a 12:01 UTC |
| Plano B (`~/.claude/settings.json`) | num container novo estava **AUSENTE**; regravado por autorização dele com `hooks_usuario_plano_b.py --apply`; `--check`: INSTALADO | 01/12 |

## NÃO observado (continua não provado)
- **Bloqueio do `Stop` pelo guard de contexto**: o uso ficou em 23% (< 55%), então o bloqueio e a entrega do prompt selado a uma sessão nova **não** ocorreram nesta sessão. A observação de 58% de outra sessão está em `PENDENCIAS_ABERTAS.md`.
- **Hook de perguntas automatizadas disparando sozinho no `Stop`**: o log do canal só prova o `Stop` do canal. As perguntas deste dia foram acionadas por pedido dele ("Faça perguntas automatizadas"); não vi o hook mandar fazê-las sem pedido.
- **Hooks do plano B carregados pelo `claude` real**: o instantâneo dos hooks é do início da sessão; o arquivo regravado só vale a partir do próximo início.

## Gaps encontrados (para o lote que os fechar)
1. **Pasta de trabalho oscila** entre `/home/user` e o repositório durante a sessão (o guard avisa; os hooks do projeto continuam apontando para o repositório). Contorno: caminhos absolutos.
2. **Plano B some em container novo** (`~/.claude/settings.json` ausente): hoje depende de `--apply` autorizado a cada sessão nova.
3. **Clone do `entrada` ausente em sessão nova**: o hook do canal avisa; é preciso `add_repo` (push) e clone raso a cada sessão.
4. **`passagem_auditoria.py --check` parecia lenta, mas espera o prompt de start por stdin**: sem ele fica parada até o limite de tempo (observado em 01/12; com stdin vazio devolve `FALHA prompt: prompt de start ausente`). Não é lentidão do código; a chamada correta passa o prompt por stdin ou `--prompt-file`.
5. **O guard arma por prompt**: pode passar do limite (58% contra 55% numa observação anterior) antes de armar.

## Limites
Log e estado são do container desta sessão; não provam o comportamento em outro aparelho. Nada aqui altera hooks; corrigir os gaps é lote próprio.
