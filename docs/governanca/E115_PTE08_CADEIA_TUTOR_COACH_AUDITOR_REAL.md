# E115 — PTE-08: cadeia Tutor, Coach e Auditor com subagents reais, 02/12/2026

Lote B1-PONTE-5 (PR #255). **Registro de engenharia, não contrato.** Tudo SINTÉTICO e OFFLINE; nenhum dado do estudante, nenhuma rede, nenhuma escrita no `entrada`.

## O que rodou
Orquestrador (código `rodada_tutor_coach.montar_pacote`) -> **Tutor** (subagent real, só o pacote e o perfil) -> código valida (`validar_saida`) -> **Coach** (subagent real, com o hash da saída do Tutor) -> código valida e monta a `rodada` -> **Auditor** (subagent real que só recebe o registro) -> código valida (`validar_auditoria`, novo). Fixtures em `tests/fixtures/subagents_e2e_20261202/`; verificação: `python scripts/ponte_subagents_e2e.py --dir tests/fixtures/subagents_e2e_20261202` (8 testes).

## Resultado
- **Tutor, 1ª saída:** RECUSADA por código (`RESUMO`, 187 caracteres; o limite do código é 120). O erro foi do **pedido do orquestrador** (eu escrevi 200). Refeita com o limite explícito: aceita (86 caracteres). A 1ª saída fica como fixture de contraprova.
- **Coach:** aceito (97 caracteres), viu o hash do Tutor (`coach_viu_tutor` verdadeiro). **Auditor:** `APROVADA_COM_RESSALVAS`, 4 achados (2 MEDIA e 2 BAIXA).
- Achados viraram itens de tratamento em `state/BLOCOS.json`: PTE-09 (limite fora do pacote), PTE-10 (esquema fechado força respostas vagas; **decisão dele** para mudar), PTE-11 (lembrete sem rotina autorizada e idempotência).

## Limites
Auditor da **mesma família** do modelo (independência limitada); veredito é opinião de LLM sobre dado não confiável (o código só confere forma e coerência veredito x gravidade); n = 1 rodada; nada prova Tutor e Coach reais com o estudante, a Zapia nem o START lido por um LLM implantado. As ferramentas dos subagents não foram restringidas por código (restrição só por instrução).
