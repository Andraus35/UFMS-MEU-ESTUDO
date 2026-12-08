# E140, plano para o desempenho persistir no repositório privado de dados (08/12/2026)

**Registro de engenharia e plano, não contrato.** Pedido dele em 08/12/2026: "Ligar o que precisamos para avançar. Já há repositório para isso (`ufms-meu-estudo-dados`)" e "O desempenho precisa persistir no repositório. O tutor e o coach precisam dele para me ajudar". **Nada aqui liga flag, abre janela, grava resultado ou altera `settings.json`.** O roteiro completo, com os passos e as provas, é o `E133_ROTEIRO_UNICO_DESEMPENHO_PRIVADO.md`; este arquivo diz **o que ele pediu, o que falta e quem faz cada ato**. Nenhum token, nome ou e-mail dele entra aqui.

## O que ele quer, em três peças
1. **Gravar** o desempenho real (caderno resolvido: total, acertos, erros, não respondidas, data, resultado por tópico) no `ufms-meu-estudo-dados` (privado), nunca no repositório público.
2. **Persistir** entre sessões (hoje só há o plano de 59 dias e um evento sintético de 18/11; zero resultado individual real).
3. **O Tutor e o Coach lerem** a projeção desse desempenho. Hoje nenhuma sessão tem acesso à projeção (S6-R9): a leitura é a **C6, PR próprio com aprovação dele**.

## Por que não é um único interruptor
- A flag que o `registrar_plano` e os registros pessoais exigem é `personal_results_writes_enabled` (hoje `false` em `settings.json`). O E133 manda ligá-la **só na etapa B**, em PR próprio, com a CI ajustada de propósito (`ci_gate_contract.py`, S7-R11), depois da **etapa A** verde.
- A etapa A usa só `storage.private_flow_promotion_enabled`, **um caderno real, um evento, janela de até 24 h**, e a `personal_results_writes_enabled` fica `false`.
- Ligar a flag antes da etapa A deixaria qualquer gravação pessoal valer sem a prova do ciclo. Por isso a ordem abaixo.

## Ordem (resumo do E133; quem faz cada coisa)
| Ordem | Ato | Quem | Estado em 08/12/2026 |
|---|---|---|---|
| 1 | Tokens novos (P9: `zapia_dados` e `zapia token`), valor só em campo oculto | ele | relatado em 06/12 (expiram em 2027-07-31); desvio da S7-R4 registrado |
| 2 | Resolver UM caderno real no TEC e anotar o resultado (só relato; não vai ao chat público nem ao repositório público) | ele | **pendente** |
| 3 | Pré-voo de abertura verde (`coleta_preflight.sh` e `piloto_preflight.py --modo abertura`) | ele coleta, a sessão confere | **pendente** |
| 4 | Frase literal: `Aprovo a janela do piloto: PR #<n>, head <sha completo>.` (o atalho "Mesclar" não vale) | ele | **pendente** |
| 5 | PR de janela (liga só `private_flow_promotion_enabled`, 24 h) | a sessão abre, ele mescla (`Aprovo o merge do PR #<n>, head <sha completo>.`) | depois do passo 4 |
| 6 | Ciclo do piloto, leitura de volta e fechamento da janela (PR de fechamento) | ele (script no Termux), a sessão relata | depois do passo 5 |
| 7 | **Etapa B:** PR que liga `personal_results_writes_enabled`, com a CI ajustada | a sessão propõe, ele decide (decisão separada e expressa) | só depois do passo 6 verde |
| 8 | **C6:** o Tutor e o Coach passam a ler a projeção | PR próprio, aprovação dele | depois da etapa B |

## O que a sessão de engenharia faz sem ele (já feito ou pronto)
- Validação offline ponta a ponta (E133): números manuais, portão de promoção, projeção e conferência de idade, com 7 testes e 6 mutantes mortos.
- Plano de estudo v2.3 com o top 10 por folhas do TEC (`PLANO_V2_3_UFMS_20261208.md`), que o Tutor usa enquanto o desempenho real não persiste.

## Limites e riscos
- **Prazo:** a prova é em 17/01/2027. A etapa A cabe; a etapa B e a C6 podem não caber. Até lá o plano usa o que ele disser na conversa e a grade 7/15/30 continua valendo.
- **A sessão não lê o repositório privado de dados nem os segredos.** O relato dele não é prova independente.
- **Vermelho (dado pessoal em repositório público, flag pública `true`, token exposto, janela acima de 24 h):** fechar a janela, revogar o token e, se preciso, apagar o repositório privado (S7-R8).
- O repositório do projeto é **público**: nenhum resultado individual entra nele; só a flag, a janela e os recibos sem números.

## Próximo ato dele
Passos 1 a 3 (tokens conferidos, um caderno real resolvido e o pré-voo). Depois disso, a sessão abre o PR de janela e ele cola a frase literal do passo 4.
