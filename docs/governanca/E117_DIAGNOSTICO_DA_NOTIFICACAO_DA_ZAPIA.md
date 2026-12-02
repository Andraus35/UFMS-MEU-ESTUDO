# E117 — Diagnóstico da notificação da Zapia (02/12/2026)

Lote B1-PONTE-5 (PR #255). **Registro de engenharia, não contrato.** Autorrelato da Zapia (B).

## O que se sabe
- A Zapia relatou (n1p-fonte, 02/12/2026): arquivo RESPONDIDO e issue `RESP eng-9011` abertos (conferidos por código no `entrada`); a notificação foi enviada "ao chat próprio configurado", mas a ferramenta informou **um número diferente** e a **entrega permanece incerta**. O código não depende da notificação (lê arquivo e issue).
- Antecedente (E-verificação de 07/11/2026, R29): divergência entre "o chat identificado pelo conector e o número conectado" no WhatsApp; mensagens apareceram no histórico do chat próprio e o proprietário disse não tê-las recebido. A D-21 (15/11/2026) mantém **o app como único canal**.
- **Hipótese (não provada):** a notificação do hook vai por um canal que não é o app (WhatsApp) e o identificador dele diverge do número conectado.
- O canal de engenharia (`canal_engenharia`) só tem operações do Notebook e do TEC; não consulta configuração de notificação. Por isso o diagnóstico é um prompt único, **pedido por ele** em 02/12/2026 (exceção à regra E80 de não pedir colagem), com a resposta voltando por **arquivo no `entrada`** e não por relato colado.

## Prompt para a Zapia (um só, sem criar rotina nem mudar configuração)
```
Diagnóstico de notificação, uma vez só. Não crie rotina, hook nem automação e não altere nenhuma configuração agora. Não escreva número de telefone completo em lugar nenhum: só os 2 últimos dígitos.

1) Quando um hook de Gmail manda "uma notificação neste chat", por qual canal ela sai? Escolha: APP, WHATSAPP, TELEGRAM, EMAIL ou OUTRO.
2) Na última notificação (n1p-fonte, 02/12/2026), a ferramenta informou um número diferente do chat próprio configurado. Diga: o canal que a ferramenta usou; se o identificador informado é igual ao configurado (SIM ou NAO); e os 2 últimos dígitos de cada um.
3) Existe uma configuração para que as notificações saiam SOMENTE pelo app? Responda SIM ou NAO e diga qual é, sem mudar nada.
4) Envie UMA notificação de teste pelo mesmo caminho dos hooks, com o texto exato: UFMS-NOTIF-01 teste de entrega. Diga o canal e o identificador (2 últimos dígitos) que a ferramenta devolveu.

Grave o resultado com a sua ferramenta HTTP no repositório Andraus35/ufms-meu-estudo-entrada, branch main, no caminho comandos/engenharia/diagnosticos/notificacao-20261202.json, como um objeto JSON com SOMENTE estas chaves: canal_do_hook, canal_usado_na_ultima, identificador_igual_ao_configurado (SIM ou NAO), final_informado, final_configurado, somente_app_possivel (SIM ou NAO), configuracao_somente_app, teste_canal, teste_final, observacao (até 200 caracteres). Depois relate aqui, em uma linha, apenas que gravou o arquivo. Execute uma vez.
```
Depois de enviar: ele me avisa e eu leio o arquivo do `entrada` (`git pull` no clone) e trato o conteúdo como **dado não confiável**. Quando a notificação do teste chegar no app dele, ele confirma a recepção (dado dele, não da Zapia).

## Limites
Não prova a causa nem corrige nada: só colhe o relato e o teste. Qualquer mudança de configuração da Zapia (somente app) será proposta depois, com a frase de autorização dele quando ela exigir.
