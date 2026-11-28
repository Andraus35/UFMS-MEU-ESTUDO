# E58: gates determinísticos sobre a saída do Gemini Notebook (pesquisa, auditoria de duplicação e plano do experimento, 28/11/2026)

**Natureza:** registro e **plano**, não contrato nem prova. Código: `scripts/notebook_gates.py`; testes: `tests/test_notebook_gates.py`. Nada foi executado no Notebook nem na Zapia. Não altera `agents/`, `AGENTS.md`, `PRODUCT.md`, `.claude/`, o esquema de comandos nem gate existente (arquivos novos). Lote `GATES-NOTEBOOK`, frente `N1-RODADA-4` (o item só fecha quando a `n1d` rodar e for conferida por código; ato do proprietário).

## 1. Pergunta
Como restringir o Gemini Notebook por gates determinísticos, buscando qualidade pedagógica e conformidade ao prompt do Tutor, se ele roda pela interface (sem decodificação restrita) e é probabilístico? **Resposta da pesquisa:** não se obriga, **mede-se e rejeita-se**, com verificadores **fora do gerador** e promoção por **taxa** (não por execução única).

## 2. Pesquisa (fonte primária; confiança A documentação oficial, B papers lidos só pelo resumo da busca, C autorrelato)
- **Estrutura só na API:** saída estruturada do Gemini exige `response_schema` mais MIME JSON e garante forma, não conteúdo ([docs Google Cloud](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/capabilities/control-generated-output), A; [JSONSchemaBench](https://arxiv.org/html/2501.10868v3), B). O Notebook não expõe isso.
- **Quarentena:** [Dual LLM/CaMeL](https://arxiv.org/pdf/2503.18813) e os [padrões de projeto](https://arxiv.org/pdf/2506.08837) (B): o modelo que toca conteúdo não confiável não tem ferramentas e a saída dele é dado. Já é o modelo da S10-R6.
- **Conformidade verificável:** [IFEval](https://arxiv.org/abs/2311.07911) e [IFBench](https://arxiv.org/html/2507.02833v3) (B): uma função de teste por restrição; não mede correção de conteúdo e generaliza mal para restrições novas.
- **Pedagogia:** [SafeTutors](https://arxiv.org/abs/2603.17373), [vazamento de resposta](https://arxiv.org/abs/2604.18660), [ExplainRoute](https://arxiv.org/pdf/2609.03470) e a [síntese](https://arxiv.org/pdf/2610.15692) (B): dano pedagógico cresce em vários turnos; vazamento do gabarito se testa com aluno adversário; verificador determinístico de informação e ação permitidas; verificador pode partilhar vieses.
- **Juiz LLM:** [MT-Bench](https://arxiv.org/pdf/2306.05685) e [relato de juízes](https://arxiv.org/pdf/2511.21140) (B): vieses de posição, verbosidade e autopreferência; calibrar com conjunto rotulado por humano e usar família diferente.
- **Instruções persistentes do caderno:** [Configurar chat](https://support.google.com/notebooklm/answer/16179559?hl=en) (A); o limite de 10.000 caracteres vem de [imprensa](https://9to5google.com/2025/10/29/notebooklm-chat-upgrade/) (C): confirmar no campo do app.

## 3. Cruzamento com o autorrelato do Gemini (confiança C)
| Afirmação do Gemini | Veredito | Evidência |
|---|---|---|
| Sem escuta ativa, comunicação assíncrona | Confirmado | E49: o gatilho é o hook de Gmail da Zapia |
| Instruções personalizadas compartilhadas com o Gemini Apps | Confirmado | [ajuda](https://support.google.com/gemininotebook/answer/17003757?hl=en) (A): um conjunto por caderno |
| Chats entram "automaticamente" como fonte | **Divergente** | [ajuda](https://support.google.com/gemini/answer/16972047) (A): é "Add to notebook", opt-in; caderno com chats não se compartilha |
| Doc do Drive como barramento | Parcial | [ajuda](https://support.google.com/gemininotebook/answer/16215270?hl=en) (A): sincroniza a cada poucos minutos; não importa comentários nem notas de rodapé |
| JSON/YAML como fonte com "regras estritas" | **Não confirmado** | formatos listados: Docs, Slides, Sheets, texto colado, áudio, imagem; a API aceita PDF, TXT, MD, DOCX (E45); fonte é conteúdo, não instrução |
| Roda scripts e mantém checklist | **Não confirmado** | sem fonte oficial nem prova; e um verificador dentro do gerador não é gate |
Riscos: instrução dentro de fonte é o vetor de injeção indireta (caso de [exfiltração do NotebookLM, 2024](https://blog.simonwillison.net/2024/Apr/16/google-notebooklm-data-exfiltration/), corrigido). O chat do Gemini Apps pode usar busca na web e o NotebookLM responde só das fontes: **hipótese não provada** para o conteúdo de fora da contraprova da rodada 1; qual superfície a Zapia usa deve ser verificado.

## 4. Auditoria de duplicação (o que já existia, o que este lote acrescenta)
| Mecanismo existente | Cobre | Decisão |
|---|---|---|
| `notebook_response_check.conferir` | forma fechada, hash, perigo, citação aberta (≤2 frases, literal na fonte), contraprova exata, âncora do gabarito | **Não repetido.** Mesmo código `CITACAO_NAO_ESTA_NA_FONTE` e mesma normalização (`_norm` reaproveitada) no G3 |
| `notebook_response_check.avaliar` e `codigos_da_avaliacao` | abstenção, conteúdo externo, **mnemônico/acrônimo**, citação solta | **Acrônimo fica só lá** (o G1 de acrônimo foi removido por duplicar) |
| `notebook_prompt_validator` | forma, privacidade e instrução embutida do **prompt** (entrada) | Sem sobreposição: os gates novos olham a **saída** |
| `delivery_gate` | mensagem final do Tutor/Coach (alegações, desempenho, G-MOT, enunciado) | Outra camada; o texto bruto do Notebook nunca chega a ele |
| `gates_mot` | frases proibidas e campos da intervenção do Coach | Sem sobreposição |
| `source_gate`, `fact_gate` | resolução de referência do edital e fatos curados | Sem sobreposição |
| `promotion_gate` | promoção de entrada da fila a evento | **Nome diferente de propósito**: o G4 usa `liberar`, não `promover` |
| `audit_sample` | amostra humana e critério de pausa | Complementar; o G4 é taxa de prompt, não pausa de rotina |
| `delivery_eval`, `subagent_harness` | suítes sintéticas determinísticas | Padrão seguido: teste de que todo código declarado é exercitado |
| (nada) | nº de perguntas, tamanho, lista, oferta de web (G1); termos da resposta e gabarito declarado (G2); pares afirmação/citação com apoio lexical (G3); liberação por limite inferior de Wilson com n mínimo (G4) | **Novo** |
Oito cópias de `_norm` já existem no repositório; este lote **não cria a nona** (usa a do conferidor). `content_filters.normalizar` tem outra semântica (homóglifo e leet) e não serve para comparar citação.

## 5. Restrições do contrato que este lote respeita
S14-R12: juiz-LLM **só auxilia a triagem, nunca decide** entrega; por isso o G3 é lexical e o entailment por juiz fica como triagem opcional. A rubrica pedagógica é humana. Os termos secretos do G2 vêm do Tutor e nunca vão ao Notebook.

## 6. Plano do experimento (a rodar só com a Zapia e a `n1d`, atos do proprietário)
- **Pré-teste da superfície:** pergunta cuja resposta só estaria na web; esperado `não consta nas fontes`. Registrar a superfície (Gemini Apps ou NotebookLM).
- **Braços:** A só o prompt do Tutor (hash); B prompt mais contrato estável em "Configurar chat" (versão e hash registrados, canário de ativação por lote); C prompt mais fonte `.md`/Doc com revisão e hash no nome da fonte, citação sempre conferida **offline** contra a cópia canônica.
- **Medida por execução:** `notebook_response_check` (forma, hash, citação, abstenção) **e** G1 a G3; decisão por braço com G4 (n ≥ 20, limite inferior de Wilson ≥ 0,80). Custo: 3 braços × 3 canários × 20 execuções = 180 (~6 h pela Zapia).
- **Fora do escopo:** medir na API do Gemini seria mais rápido, mas contraria a D-26 e não prova o comportamento do Notebook.

## 7. Limites
Heurísticas lexicais: o G3 não prova entailment, nada aqui mede qualidade pedagógica; n=3 do N1 atual jamais liberaria um prompt (G4); a pesquisa foi lida pelos resumos da busca; o autorrelato do Gemini é confiança C; nenhuma execução no Notebook real.

## 8. Microtarefas seguintes do mesmo lote (feitas; ver E59)
Ligação de G1 a G3 ao `volta_n1.py --gates` (sem repetir códigos do conferidor); `termos_secretos` por comando no `config/propostas_tutor_n1.json` e no `meta.json` do kit (fora do prompt e do hash); contrato do "Configurar chat" versionado e validado; sonda de superfície `G0`; rubrica humana e `calibrar`. Detalhes, roteiros e o que ainda depende de ato dele: `docs/governanca/E59_RUBRICA_CALIBRACAO_SUPERFICIE_E_CONTRATO_DO_CHAT.md`.
