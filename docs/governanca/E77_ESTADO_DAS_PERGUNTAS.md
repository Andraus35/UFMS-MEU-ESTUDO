# E77: o estado gravado em PERGUNTAS.json, hook e script juntos (item PP-17), 30/11/2026

**Natureza:** entrega do item `PP-17` (achados A6 e A14 de `AUDITORIA_HERANCA_20261129.md` e `AUDITORIA_FIM_DE_SESSAO_20261129.md`; gate G4.2 do bloco 4). Toca `.claude/hooks/perguntas_boas_praticas.py` (arquivo de contrato) com a autorização dele de 29/11/2026 (`state/WORKFLOW.json`, item PP-17). Não toca `agents/`, `AGENTS.md`, `PRODUCT.md` nem `.claude/settings.json`.

## O defeito (verificado nas entradas de `memory/PERGUNTAS.json`)
O hook (que lê) e o script `scripts/registrar_perguntas.py` (que grava) **montavam a string do estado cada um por conta própria** e o hook comparava o **texto inteiro**, título do item incluso. Consequências:
1. **Fila vazia:** o campo `estado` gravava `próximo item da fila: None — None` (A6).
2. **`--estado` livre:** o script aceitava qualquer texto que começasse com o prefixo; as entradas escritas à mão (`ciclo ativo RM-09 / PR #234; head e0dc512; proximo item: PP-10`) **nunca** igualavam o que o hook lia, e a pergunta se repetia em toda sessão nova (A14: o arquivo ficava desatualizado e ninguém percebia).
3. **Título no meio da comparação:** reescrever só o título de um item da fila reabria a pergunta sem que nada tivesse mudado.

## O que mudou
| Peça | Comportamento |
|---|---|
| `scripts/estado_perguntas.py` (novo) | **Um** formato (`montar`), **uma** leitura (`ler`, devolve a chave `{tarefa, pr, estado, proximo}` ou `None`) e **uma** comparação (`mesmo_estado`, só pela chave: ciclo, PR, situação e **id** do próximo item, sem título). Fila vazia vira `nenhum item livre`, nunca `None`. Ciclo sem tarefa, PR ou situação não gera estado (vazio). Texto fora do formato **nunca** é igual a nada: na dúvida, pergunta. |
| `scripts/registrar_perguntas.py` | Usa o módulo; **recusa** gravar estado que o hook não saberia ler (`--estado` livre ou antigo) e recusa se não conseguir ler o estado real; cada entrada passa a levar a `chave`. |
| `.claude/hooks/perguntas_boas_praticas.py` | Usa o mesmo módulo (não monta mais a string nem roda subprocesso); compara a chave; estado registrado fora do formato não vale; módulo ausente: o hook falha **aberto** (não bloqueia). Continua só lendo. |
| `memory/PERGUNTAS.json` | Nova entrada no formato correto, gravada **pelo script**, com as respostas desta sessão (aprovação dos gates, da ordem 4, 3, 5 e do CM no bloco 2). As entradas antigas ficam (histórico); o hook só lê a última. |

## Testes (`tests/test_estado_perguntas.py`, 19; `tests/test_hook_perguntas.py` ajustado)
Formato: ida e volta, fila vazia sem `None`, ciclo incompleto, **texto livre e formato antigo não são lidos**, comparação só pela chave (outro título igual; outro PR, tarefa, situação ou próximo item diferem). Script: grava a chave, recusa estado escrito à mão, não grava sem ler o estado real, fila vazia legível. **Ida e volta hook e script** (projeto isolado): sem registro pergunta; depois do registro **não repete**; mudou o próximo item, o PR ou a situação **bloqueia mostrando o que mudou**; só o título mudou **não repete**; fila vazia registrada **não repete**; entrada antiga em texto livre **pergunta como antes**; os dois arquivos usam o mesmo módulo e nenhum monta a string. Repositório real: a última entrada de `PERGUNTAS.json` é legível e traz a chave. `test_hook_perguntas.py` passou a travar o subprocesso **só** no módulo.

## Evidência com o `claude` real (`E77_EVIDENCIA_PERGUNTAS_20261130.json`)
- **perguntas-persistido:** o script real gravou o estado; o `claude` fez o commit; o hook leu o arquivo, reconheceu o **mesmo estado** e **não bloqueou** (0 bloqueios), em um processo que não conhece a conversa do registro.
- **perguntas** (contraprova, sem registro): bloqueou 1 vez e o harness respeitou (o turno continuou); também prova que o hook com o módulo único segue funcionando no `claude` real.

## Limites (honestos)
- **Não observado:** a resposta do modelo à pergunta (`-p` não tem quem responda ao `AskUserQuestion`); o estado real deste repositório no `claude` real (as rodadas usam um `next_task.py` fixo; o repositório real é coberto só por teste); n = 1 por modo.
- A chave é `tarefa, PR, situação, id do próximo item`: mudança **dentro** do mesmo item (decisão nova, bloqueio que saiu) não reabre a pergunta. É a troca deliberada de precisão por silêncio; quem quiser a pergunta de novo muda o estado do ciclo.
- Quem ignora o script e edita `PERGUNTAS.json` à mão com formato livre apenas **faz o hook perguntar de novo** (falha segura); não há gate que impeça a edição.
- O hook depende de `scripts/estado_perguntas.py` no mesmo repositório (caminho relativo ao próprio arquivo do hook); copiá-lo sozinho para outro projeto o desliga (falha aberta).
