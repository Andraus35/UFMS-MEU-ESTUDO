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

## Adendo (05/12/2026, depois de "faça você mesmo tudo que precisa"): o que eu rodei e o que continua sendo ato ou decisão dele
Com o acesso de leitura rodei, **só em leitura**, as verificações que o projeto já tem (`scripts/private_persistence_guard.py`) sobre os dados reais e li as configurações do repositório pela API:
| Controle da S7-R3 e S7-R11 | Resultado em 05/12/2026 | Quem fecha |
|---|---|---|
| **P1** repositório privado | **OK** (`private: true`) | feito |
| **P2** destino fixo = o repositório privado configurado (`check_destination`; também `promotion_runner.DADOS_REPO`) | **OK** | feito |
| **P3** consentimento versionado, não revogado, no escopo (`check_consent`) | **OK** (v3 e v4, sem revogação) | feito |
| **Forks desabilitados** (exigido pela S7-R11) | **FALHA: `allow_forking: true`** (`forks_count: 0`) | **ato dele** (comando abaixo); eu confirmo depois |
| **Token** fine-grained só deste repositório, sem outras permissões | **não verificável por mim** (nunca o vejo) | **ato dele** (`verifica_token`, `CONFERE`) |
| **Prova real com evento sintético, conferida por ele (W5)** | evento sintético de 18/11/2026 existe no repositório; **a conferência dele consta como relato da época** | já feito (relato); sem repetir |
| P4 a P9 e OPEN-01, OPEN-02 | **não verificados nesta auditoria** (dependem da Zapia, do token e de simulação de revogação) | ele e a Zapia; eu só conferiria o que a Zapia gravar |
| **Habilitar a escrita** (`personal_results_writes_enabled`) | **continua `false`** e `scripts/ci_gate_contract.py` **exige a flag falsa na CI**: ligá-la quebra a CI de propósito | **decisão dele, separada** (S7-R11); eu só **proponho** o PR de habilitação depois que as pré-condições estiverem provadas |
**Ato dele para fechar os forks (Termux):** `cd ~/UFMS-MEU-ESTUDO && gh api -X PATCH repos/Andraus35/ufms-meu-estudo-dados -F allow_forking=false --jq '{allow_forking,private}'` (esperado: `allow_forking: false`, `private: true`). Eu **não** alterei nenhuma configuração do repositório dele (fora do que a sessão deve fazer). **Por que não fiz sozinho o resto:** habilitar escrita de dados pessoais, mesclar PR e aplicar emenda de contrato são decisões que a regra do projeto reserva a ele, uma de cada vez (AGENTS.md).
