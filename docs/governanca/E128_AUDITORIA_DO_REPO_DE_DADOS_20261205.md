# E128 — Auditoria de leitura do repositório de dados `ufms-meu-estudo-dados`, 05/12/2026

**Registro de engenharia, não contrato.** Auditoria **só de leitura**, depois de ele liberar o acesso do aplicativo Claude GitHub ("acesso liberado", 05/12/2026): anexei em modo leitura, clonei raso no container da sessão (`/home/user/ufms-meu-estudo-dados`, **fora** do repositório público, nunca commitado) e li a estrutura e as chaves; **não imprimi nem gravei conteúdo pessoal** neste documento. **Nada foi escrito no repositório de dados e nenhuma flag foi ligada.** Resolve a parte "acesso e auditoria" da DEC-FLX-2.

## O que existe lá
- **Privado:** `private: true`, `visibility: private`, branch padrão `main`, 6 KB, sem README, sem `CODEOWNERS`, sem instruções de agente. (P1 da S7-R3: **conferido agora**.)
- **Arquivos (5):** `consent.json` (v2, 15/11/2026), `consent-v3.json` (16/11/2026; escopos `resultados_estudo` e `plano_estudo`), `consent-v4.json` (18/11/2026; escopos acrescidos de `leitura_projecoes_sessoes_app_claude`); **nenhum revogado** (`revoked_at` vazio). `eventos/2026-11/20261118-0b7b03d66dfc.json` e `planos/plano-2026-11-20-cb10ea15.json`.
- **O evento é a prova real SINTÉTICA da S7-R11:** `sintetico: true`, tipo `caderno_recomendado`, origem `tutor`, escritor `fluxo`, entregue por `zapia`, 18/11/2026. **Não há nenhum resultado individual** (zero eventos de resultado).
- **Um plano de estudo de 59 dias** (Método 4.2, revisões em 7, 15 e 30 dias, início 20/11/2026, prova 17/01/2027): é **dado pessoal de plano** (consentimento v3 o prevê), não resultado.
- **Layout bate com a S7-R2** (`eventos/AAAA-MM/<id>.json`, um arquivo por evento) e o **envelope** traz `comando_hash`, `hash_corpo`, `escritor`, `execucao`, `origem`, `sintetico` e `validador_sha` (parte da S7-R10).

## O que NÃO foi possível verificar ou falta
- **Proteção de branch: não existe** (`protected: false`) e o plano gratuito do GitHub **não oferece** proteção de branch em repositório privado (a API respondeu "Upgrade to GitHub Pro"). A defesa continua sendo o **token fine-grained** só deste repositório (D-09, S7-R4).
- **Token:** não é verificável por esta sessão (nunca o vi, e não devo). O `CONFERE` do token é ato dele (`verifica_token`).
- **O que a S7-R11 ainda exige para habilitar a escrita de resultados:** P1 a P9 provados (P1 agora conferido por leitura; P3 e demais ainda por relato), OPEN-01 e OPEN-02 resolvidos, token conferido, **decisão separada dele** de ligar a flag `personal_results_writes_enabled` (hoje `false` em `settings.json`). **Nada disso mudou.**
- Não conferi o histórico completo (clone raso, 1 commit visível `promover evento`) nem a autoria dos commits além do nome do autor.

## Efeito sobre a DEC-FLX-2 e o B9D
- **Onde guardar já está decidido e existe** (este repositório, com consentimento v4 que cobre `resultados_estudo`). O que falta é **habilitar a escrita**, decisão dele pelo caminho da S7-R11, e **não** pelo B9.
- **Até lá**, a medição do B9B/B9D continua **só com dados sintéticos ou agregados sem dado pessoal** (`analisar_medicao` recusa resultado individual).
- O plano e o consentimento v4 já estão lá; **o evento sintético confirma que o caminho de escrita funcionou uma vez** (18/11/2026, autorrelato da época).

## Limites
Auditoria de leitura de um clone raso; não prova que o token tenha escopo mínimo, nem que a Zapia só escreva por comando assinado; a ausência de proteção de branch é limite do plano, não defeito corrigível por esta sessão.
