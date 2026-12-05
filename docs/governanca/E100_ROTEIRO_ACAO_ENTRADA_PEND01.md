# E100 — Roteiro para o proprietário aplicar a mudança da ação do `entrada` (PEND-01; PR #245)

**Natureza:** **roteiro, nada aplicado.** O `entrada` é privado e fora deste PR; a mudança é **ato dele** (decisão de 30/11/2026). Este documento diz o que mudar e o que **não** está provado. Nada abaixo foi executado no `entrada`.

## O que o runner passa a fazer (já está no código deste repositório, desligado)
`scripts/command_box_runner.py` aceita `contexto["gate_entrada"]` (opcional). Sem ele, o comportamento é o de antes. Com ele, depois de a caixa aceitar um comando e **antes** de copiá-lo para `comandos/validados/`, o runner chama o gate montado por `scripts/entrada_ligacao.py`: plano irmão `comandos/planos/<mesmo nome>` presente e válido, anterior ao comando, recibo do START conferido, alegações e citações conferidas, capacidade assinada. Rejeição vira `comandos/rejeitadas/<nome>` com código `GATE_...` (só código e id). Erro transitório de API **mantém** a entrada.

## O que o `main()` ainda NÃO faz (falta para ligar; micro tarefa seguinte)
`main()` não monta o gate. Para ligar é preciso: (1) ler as duas chaves do Corretor do ambiente; (2) montar `ler_arquivo` (a leitura da caixa), `horario` e `contexto_entrega_do_repositorio`; (3) passar `gate_entrada` ao `executar`. **Não alterei o `main()`** porque a escolha da fonte do horário (abaixo) é decisão dele e porque ligar sem o segredo cadastrado faria todo comando ser recusado.

## Decisão pendente que este roteiro NÃO resolve: a fonte do horário

> **DECIDIDO (ele, 01/12/2026; E101): a fonte é a primeira observação do runner**, não a data do commit git. O texto abaixo é o registro da decisão pendente, mantido como histórico (corrigido em 05/12/2026, AUD-03).

Ele decidiu "horário do commit". **Achado adversarial:** a data de um commit git é escolhida por quem commita e **pode ser antedatada**; só vale se o commit for feito pela **API do GitHub** (data do servidor). Opções, da mais forte à mais fraca: (a) **primeira observação do runner** (o runner grava `comandos/ledger/visto-...` com o relógio dele; o plano precisa ter sido visto em execução anterior à primeira observação do comando); (b) data de commit da **API do GitHub** (`committer.date` definida pelo servidor, só se a Zapia escreve pela API); (c) data do commit git (fraca). Recomendo (a). Sem resposta dele, a ligação não avança.

## Passos do ato dele (quando a decisão acima estiver tomada e o `main()` ligado)
1. Cadastrar como **segredo da ação do `entrada`** (Settings do `entrada`, Secrets) as duas chaves do Corretor (aprovação e gateway; 32 bytes ou mais cada, geradas por ele fora do repositório e fora de qualquer sessão do modelo). **Nunca** colar as chaves no chat.
2. No workflow da ação: passar os segredos só ao passo do runner, fixar `--validador-sha` no commit mesclado que contém a ligação e, **se a fonte for commit git**, usar `fetch-depth: 0` no checkout.
3. Conferir que `comandos/planos/` **não** é lida como caixa de comandos (o runner só lê `.json` direto em `comandos/`).
4. Rodar uma execução com um comando sintético e **plano ausente** e confirmar que ele vai para `comandos/rejeitadas/` com `GATE_PLANO_AUSENTE`; depois um com plano válido anterior e confirmar a promoção.

## Limites
Nada disto prova que a Zapia leia só de `validados/` (autorrelato) nem que o Tutor ou o Coach real passe por aqui. O plano prova ordem **plano antes do comando**, não antes da leitura de dado externo. O gateway criado pela ligação tem ledger em memória por execução; a repetição entre execuções é do ledger durável do runner. A chave de parada `private_flow_promotion_enabled` continua valendo por baixo de tudo e hoje está falsa.
