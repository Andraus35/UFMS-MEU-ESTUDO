# E80: hook que obriga o orquestrador a usar o canal de engenharia com a Zapia (29/11/2026)

**Natureza:** mudança em `.claude/` (pasta protegida) **por pedido expresso do proprietário** nesta conversa: "se obrigue via hook a usar esse caminho de engenharia agora". Sem esse pedido não se toca `.claude/`. Não altera `AGENTS.md`, `PRODUCT.md`, `agents/` nem contratos de comando.

## O que o hook impõe
Arquivo `.claude/hooks/canal_obrigatorio.py`, ligado em `.claude/settings.json` no **Stop** (síncrono, 15 s, pode bloquear), no **SessionStart** (`--resumo`) e no **UserPromptSubmit** (`--resumo-curto`). Só **lê** o repositório e o transcript: sem rede, sem token, sem processo filho (teste confere); a **única escrita** é o registro de diagnóstico opcional, só metadados (seção abaixo).
- **R1, conferir:** se o clone local do `entrada` tem resposta da Zapia no canal **sem conferência** (`a_conferir` de `canal_engenharia.estado`), o turno não termina. O motivo manda rodar `canal_engenharia.py --conferir <id>` e gravar `registro/<id>.json`. Pedido ainda **aguardando** resposta **não** bloqueia (esperar a Zapia é legítimo).
- **R2, não pedir colagem:** a **última mensagem do turno** não pode mandar o proprietário colar algo na Zapia nem trazer de volta o relato dela. Exceções: (a) a colagem única de **criação de hook** (marcadores `<<<INÍCIO PARTE` ou `INICIO … FIM`), que só ele pode fazer; (b) a linha literal `CANAL_INDISPONIVEL: <motivo>`, para quando o canal realmente não puder ser usado. O motivo do bloqueio manda usar pedido em `comandos/engenharia/pedidos/` + issue `ENG`, `ASK` ou `N1X`.
- **SessionStart e UserPromptSubmit:** imprimem a regra e o estado do canal (`aguardando_resposta`, `a_conferir`, `parada_ativa`), para a sessão nascer com isso e para ela voltar a cada mensagem.
- **Falha aberta:** erro, transcript ilegível, JSON ruim ou clone ausente deixam encerrar (sem clone, a R2 ainda vale). `stop_hook_active` verdadeiro também deixa encerrar (sem laço).

## Correção e validação determinística de H2 e H4 (29/11/2026)
- **Causa do "não bloqueou" nesta sessão:** o Claude Code tira um **instantâneo dos hooks no início da sessão**; o hook entrou no `settings.json` depois. Em processo novo funciona. Um defeito real também foi achado: o `Stop` entrega o campo **`last_assistant_message`** e o hook lia o transcript, que pode ainda não conter a última mensagem. Agora o campo do evento vale primeiro; o transcript é só reserva.
- **H4 reforçado:** além do `SessionStart`, `--resumo-curto` roda no **`UserPromptSubmit`**, e a regra e o estado do canal entram no contexto a cada mensagem do proprietário.
- **Diagnóstico:** `CANAL_OBRIGATORIO_LOG="$HOME/.claude/canal_obrigatorio.log"` nos três comandos grava uma linha por evento, **só metadados** (evento, nomes das chaves, decisão, tamanho; nunca texto nem valores). É a **única escrita** do hook (anexar, só com a variável); erro de escrita não muda a decisão.
- **Validador repetível:** `scripts/validar_hooks_harness.py --executar` roda o `claude -p` real num projeto temporário com o hook real e avalia o registro: H4 = `SessionStart` e `UserPromptSubmit` rodaram; H2 = o `Stop` trouxe `last_assistant_message`, decidiu R2 e o turno continuou (`num_turns` ≥ 2) ou um `Stop` posterior deixou encerrar. Não entra na suíte (rede, credencial, ~US$ 0,10). Evidência de 29/11/2026: 3 execuções reais, todas com `SessionStart`, `UserPromptSubmit` e `Stop` com R2 e continuação.
- **Testes:** `tests/test_hook_canal_obrigatorio.py` (28) e `tests/test_validar_hooks_harness.py` (13, com um `claude` falso que dispara o hook real).

## Limites e o que NÃO está provado
1. **Heurística, não prova semântica.** A R2 casa **padrões de frase** ("cole … na Zapia", "traga a resposta da Zapia aqui" e variantes). Uma frase diferente passa. Não impede, por exemplo, pedir a colagem de outro jeito; só pega as formas comuns. O contrário também ocorre: um falso positivo manda reescrever (a saída é a linha `CANAL_INDISPONIVEL:`).
2. **Só vale onde o hook roda:** esta configuração é do projeto; um cliente que ignore o `settings.json` não é obrigado. Não substitui revisão humana. **Verificado (29/11/2026):** a configuração **não** vale numa sessão já iniciada, porque o Claude Code usa o instantâneo de hooks do início; vale em processo novo (provado com `claude -p`).
3. **Autoridade do bloqueio:** o hook é do próprio projeto; o proprietário pode desligá-lo editando o `settings.json` (PR e aprovação).
4. **O canal em si** segue com os limites do E49, E78 e E79 (hooks ENG, N1X e ASK; ativação por e-mail do GitHub; resposta é autorrelato e dado não confiável).
5. A R1 depende do **clone local** do `entrada`, lido sem prova do HEAD remoto.

## Testes
`tests/test_hook_canal_obrigatorio.py` (17 testes, o hook roda como processo com transcript e `entrada` sintéticos): 8 pedidos de colagem bloqueados, conversa comum e menções ao canal passam, as duas exceções, só a última mensagem do turno conta, turno anterior não conta, R1 bloqueia até o registro existir e não bloqueia pedido aguardando, R1 vem antes da R2, sem laço, falha aberta (arquivo ausente, JSON ruim, registro corrompido, clone link simbólico), resumo com e sem clone, ligação no `settings.json` e ausência de rede/escrita/token. Contagem de hooks do Stop atualizada em três testes que fixavam 2 hooks.
