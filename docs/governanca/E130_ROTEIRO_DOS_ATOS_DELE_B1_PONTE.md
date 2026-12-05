# E130 — Roteiro dos atos dele no B1-PONTE (pedido dele de 05/12/2026)

**Registro de engenharia, não contrato.** Complementa o `E113` (guia geral). Cada comando traz o diretório. Hoje a ponte tem **n pequeno** (13 execuções reais do chamador até a n1n, mais as de 05/12 do canal N1X) e o G4 **não está liberado** (n alvo 20 por prompt, Wilson ≥ 0,80).

| Ato | Item | Quando | Como (Termux) | Eu confiro |
|---|---|---|---|---|
| 1 | **PP-01** rótulo formal da n1e | quando você puder | `cd /home/user/UFMS-MEU-ESTUDO && python scripts/volta_n1.py --entrada ~/ufms-meu-estudo-entrada --meta ~/n1/meta.json --fonte ~/n1/fonte-n1.txt --gates` e me traga **só o veredito e os códigos** (nunca texto do Notebook) | emendo o resultado da n1e |
| 2 | **PTE-14** colar o hook N1X só-app e conferir no app | já colado em 05/12 (hook `6894e510`) | nada novo; quando houver rodada, diga se a notificação **chegou e onde** | amplio o n da notificação (hoje n=1 só-app) |
| 3 | **PP-06** rotular 30 a 50 respostas pela rubrica do E59 | quando houver respostas conferidas em volume | eu preparo o material (PTE-03) com `{"rubrica": {...}, "triagem_limpa": true/false}` por resposta; você marca ok ou falha | calibro a triagem |
| 4 | **Colagem única do hook recorrente** (PTE-06) | depois de cerca de 10 execuções do chamador (faltam execuções) | quando eu avisar, `cd /home/user/UFMS-MEU-ESTUDO && python scripts/canal_engenharia.py --entrada ~/ufms-meu-estudo-entrada --prompt-hook` gera o texto do ENG; o do recorrente eu gero por código no PTE-05/06 | leio de volta o que a Zapia gravou |
| 5 | **PP-12** revogar o anexo de escrita do `entrada` | só **depois** da ponte provada | Settings do GitHub (aplicativo da sessão), ato seu | confiro por `gh api ...--jq .permissions` |
| 6 | **Limpeza das 61 branches** (E107) | quando quiser | `cd /home/user/UFMS-MEU-ESTUDO && bash scripts/termux_limpar_branches.sh` (simulação) e depois `... --apagar` | confiro por leitura |

## Limites
- Nada disto libera o G4 nem o C8 sozinho: faltam execuções reais (n ≥ 20 por prompt), os rótulos do PP-06 e os limiares aprovados (já aprovados em 01/12).
- O PTE-07 (tratar a causa das paradas) é **evidência por execuções reais** pelo chamador; cada rodada tem intervalo mínimo de 300 s e escreve no `entrada`. Sem o hook recorrente (ato 4), as rodadas vêm do chamador que eu rodo, uma por vez.

## PTE-07: execução real de 05/12/2026 (autorrelato da Zapia, confiança B)
- Rodada `n1t` (comando `contraprova`, `eng-9015`): **CONFERIDA**, veredito `PRONTO_PARA_O_TUTOR`, resposta em cerca de 2 minutos; registros no `entrada` (`N1X n1t`). Contabilidade após esta: **n = 14**; por prompt (falhas/n): contraprova 0/5, fonte 3/5, questão 2/4; por rodada isolada: sim 4/8, não 1/6; a posição e o prompt **já não aparecem confundidos** (`posicao_e_prompt_confundidos: false`), então a hipótese de ativação fria **é testável**, mas **ainda não provada nem refutada** (n pequeno). O G4 segue **não liberado**.
- **Notificação desta rodada: não observada por mim.** Se você a viu no app, me diga e eu somo ao n da notificação (hoje n=1 só-app).

## PTE-07: segunda execução real de 05/12/2026 (lote #268; autorrelato, confiança B)
- Rodada `n1u` (comando `questao`, tentativa 2, `eng-9016`): **CONFERIDA**, `PRONTO_PARA_O_TUTOR`, resposta em cerca de 2,5 minutos. Contabilidade em seguida: **n = 15**; questão passa a **2/5** falhas (antes 2/4). A notificação da `n1t` foi vista por ele **só no app** (n=2 só-app). Ainda **não** prova nem refuta a ativação fria; o G4 segue não liberado.

## Script único dos atos dele (lote #269, pedido dele de 05/12/2026: "scripts completos já com o repositório")
`scripts/termux_atos_b1.sh` reúne os comandos, **cada um com o diretório** (`cd ~/UFMS-MEU-ESTUDO && bash scripts/termux_atos_b1.sh <comando>`): `preparar` (atualiza o clone, confere `gh`, atualiza o `entrada`), `branches` (simulação da limpeza das 61), `branches-apagar` (pede que você digite `apagar`, cria a tag de arquivo e só então apaga), `pp01` (rótulo da n1e; imprime só veredito e códigos) e `status`. Variáveis opcionais: `UFMS_REPO`, `UFMS_ENTRADA` (padrão `~/ufms-meu-estudo-entrada`), `UFMS_N1` (padrão `~/n1`). **Não cola na Zapia, não leva segredo e não envia texto de estudo**; a limpeza usa o token do seu `gh`. Testes: `tests/test_termux_atos_b1.py`. Não foi executado por mim no Termux.

## PTE-12 e PTE-13: estado real (E116, 02/12/2026)
O prompt revisado da fonte **já foi aprovado e aplicado** e o código `VALIDACAO_PENDENTE` **já virou parada de ambiente** (22 de 22 mutantes mortos). O que falta **não é código**: execuções reais do prompt novo da fonte (1 de 2 conferida). O decisor do chamador as alterna com os outros prompts; a fonte é o prompt que mais falhou (3/5 no total, mistura prompt antigo e novo).

## Atos feitos por ele em 05/12/2026 (relato dele com captura de tela; conferido por leitura quando indicado)
- **Limpeza das 61 branches: FEITA e CONFERIDA por mim por leitura:** 61 tags `arquivo/branches/*` existem, nenhuma das 61 branches da lista existe mais, restam 48 branches (44 `archive/`, `ccr-9699853e-b5gizp`, `claude/ufms-meu-estudo-rm09-o778z5`, `main` e a branch de trabalho). A captura de `status` dele mostra o mesmo (48 branches, 61 tags).
- **PP-01 (rótulo formal da n1e): RODADO por ele.** Saída da captura (só campos de veredito): `entrada_coach`: origem `relatorio_tutor_n1`, **veredito `N1_NAO_PROVADO`**, confiança **B**, conferidas **1** de **3**, pendentes 0, **parados 2**, `dado_do_aluno: false`; ressalvas da própria saída: autorrelato da Zapia; gabarito conferido só pela citação da âncora e não pela resposta do Notebook; verificação contra a fonte é do Tutor (S10-R7b); **resposta fora da janela de 24 h do comando (ou anterior à emissão)**; **há resposta PARADA: o teste não foi provado**. Nenhum código fino ou de gate. **Leitura honesta:** o rótulo formal da n1e confirma que ela **não provou** o N1; não é falha nova, é o estado já registrado, agora com rótulo oficial.
- **Clone dele:** estava em `31e370f` (#268) com o `termux_atos_b1.sh` ainda fora do controle de versão (baixado pelo bloco 1); depois do merge do #269 basta `git pull` (se o git reclamar do arquivo, `mv scripts/termux_atos_b1.sh /tmp/` antes).

## Colagem única do hook recorrente (PTE-05): AINDA NÃO DISPONÍVEL
Ele quer ativar (05/12/2026, "ativar; eu crio as ordens uma por vez"), mas **o comando `hook-recorrente` foi desativado** (sai com código 3 e não gera nada): (1) o texto de `ponte_ordem.py --hook` é **cru**, e a única colagem permitida é a de criação de hook **no formato de 3 partes** (`<<<INÍCIO PARTE k/3>>>`, como em `canal_n1x.py --mensagens-atualizar`); (2) **o gatilho do hook recorrente não está decidido no repositório**: o N1X dispara por e-mail de notificação do GitHub com assunto `N1X` e o chamador já abre essa campainha, então um segundo hook só faz sentido com **outro gatilho** (assunto próprio, por exemplo `ORDEM`, ou rotina por horário). **Decisão dele pendente: qual gatilho.** Depois dela eu gero as 3 partes por código, com teste, e só então peço a colagem.
