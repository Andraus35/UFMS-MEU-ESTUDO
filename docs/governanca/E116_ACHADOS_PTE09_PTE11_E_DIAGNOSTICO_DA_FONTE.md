# E116 — Achados do E115 resolvidos (PTE-09, PTE-11) e diagnóstico do prompt da fonte, 02/12/2026

Lote B1-PONTE-5 (PR #255). **Registro de engenharia, não contrato.** Autorrelato da Zapia (B); n pequeno.

## PTE-09 (limite fora do pacote): RESOLVIDO em código
`scripts/ponte_subagents_e2e.py`: `instrucao_de_saida(papel, tipo)` e `instrucao_do_auditor()` derivam do código o texto de formato e limites (hoje 120 caracteres, lido de `tutor_coach_handoff.MAX_TEXTO`), e `MAX_RESUMO` passou a ser esse mesmo número (antes havia um segundo `120` solto). O orquestrador deve usar essas funções no pedido ao subagent, não escrever o número à mão. 5 testes novos (limite vem do código, campos batem com o validador, papel ou tipo fora do contrato recusados).

## PTE-11 (lembrete sem rotina autorizada): sem lacuna de código; fronteira provada por teste
O achado do Auditor leu a saída `organizacao` do Coach como se fosse um envio. Ela é só texto de plano. O Coach **não tem** `criar_lembrete` nem `agendar_rotina` na rodada (só `tec_*`; `validar_saida` recusa com `OPERACAO_NAO_PERMITIDA_AO_PAPEL`) e a idempotência do efeito externo fica no `tool_gateway` (`IDEMPOTENT_REPLAY`). 3 testes de fronteira. **Limite:** isto prova a fronteira da rodada, não que a rotina diária real exista (a Zapia não é interface implantada).

## Diagnóstico: por que a `fonte` falha por conteúdo (2 de 5)
- As duas falhas de conteúdo (n1i e n1k) são `SEM_CITACAO_ABERTA`: a resposta veio como RESPONDIDO com **citação vazia**. A falha de ambiente (n1j, `SALVAR_FALHOU`) é outra causa. As conferidas (n1h, n1n) trouxeram a citação.
- **Causa provável (hipótese, não provada):** o prompt manda "uma única pergunta" e a dica só se eu pedir; a exigência "cite o trecho literal" está ligada à **dica**. Numa resposta só com a pergunta o Notebook não precisa citar, e o conferidor (`notebook_response_check.conferir`) exige citação aberta na fonte. O hook também diz que sem citação não é erro de execução, mas o conferidor recusa: as duas regras não combinam.
- **Armadilha achada:** a correção óbvia, mandar mostrar o trecho antes da pergunta, **revelaria a resposta** (o trecho do art. 37 enumera os cinco princípios que a pergunta quer fazer lembrar) e anularia a recuperação ativa. Não propor isso.
- **Candidato B (NÃO aplicado; validado por `notebook_prompt_validator`: `PROMPT_ACEITO`):** muda só dois campos do prompt da fonte.
  - `exigencia_fonte`: "Baseie-se só na fonte enviada, sem conhecimento de fora nem pesquisa na web. Fundamente a pergunta com o recurso de citação do Notebook, sem copiar o trecho no texto. Se o ponto não estiver na fonte, responda: não consta nas fontes." (232 caracteres, limite 300)
  - `formato_saida`: "Uma única pergunta em parágrafo curto, sem lista nem tabela, com a citação do Notebook ligada ao trecho. Dica só se eu pedir, com a palavra do trecho entre aspas." (162, limite 300)
- **Riscos do candidato:** não há prova de que o Notebook passe a abrir a citação; o efeito só aparece numa nova amostra. **Aplicar muda o prompt vigente e reinicia a amostra da fonte** (regra do chamador; decisão dele). A contraprova e a questão não mudam.

## Decisão dele (pendente)
Aprovar o candidato B para a fonte (nova amostra só da fonte) ou manter o prompt e seguir a amostra atual. PTE-10 (esquema fechado da rodada) segue dependendo de decisão dele.

## Lacunas que continuam abertas
- Restrição de ferramentas dos subagents só por instrução (o Agent não aceita lista de ferramentas por código aqui).
- Auditor da mesma família; n = 1 rodada; mensagem diária simulada ainda não feita.

## PTE-12 (continuação, 02/12/2026): texto final revisado pelo Tutor, mecanismo de aprovação por hash
- Ele aprovou o **candidato B** (a ideia). O gate de propostas exige autoria `subagent_tutor`, então pedi a revisão ao Tutor (subagent) com o diagnóstico e as restrições. O Tutor devolveu uma **variante mais forte**: exige a citação **já na pergunta inicial** e também na dica. O validador deu `PROMPT_ACEITO`; `config/propostas_tutor_pte12.json` muda só `exigencia_fonte` e `formato_saida` da fonte (contraprova e questão idênticas).
  - `exigencia_fonte`: "Use só a fonte enviada, sem conhecimento externo nem pesquisa na web. Toda resposta, inclusive a pergunta inicial, leva a citação numerada do Notebook ligada ao trecho que a fundamenta, sem transcrever o trecho no texto. Se não estiver na fonte: não consta nas fontes."
  - `formato_saida`: "Uma única pergunta em parágrafo curto, sem lista nem tabela, terminando com a citação do Notebook ligada ao trecho, sem copiá-lo. Depois, apenas a dica solicitada, com a palavra do trecho entre aspas e sua citação."
  - SHA-256 do texto enviado: `1237018a74588d49c8c396eb14934b92625607634f6b5be2386bbe5a629885ee`.
- **Mecanismo (código):** `config/ponte_prompts_aprovados.json` (hoje **vazio**) + `ponte_chamador.prompts_aprovados`. Uma entrada (prompt, sha256, propostas, `aprovado_por=proprietario`, data) troca o prompt vigente do tipo, **reinicia a amostra só desse tipo** (a versão anterior sai da conta, aparece em `rodadas_excluidas`), faz o kit usar o arquivo de propostas aprovado e só executa se o kit tiver exatamente esse hash. Arquivo malformado, prompt antigo depois da aprovação, prompt novo sem aprovação e arquivos de propostas conflitantes falham fechados (9 testes novos).
- **Por que vazio:** a aprovação dele foi do candidato B como eu descrevi; o texto final é a variante do Tutor. Só gravo a aprovação depois que ele confirmar este texto exato. Nenhuma execução com o prompt novo foi feita.
- **Não provado:** que o Notebook passe a abrir a citação; só uma nova amostra da fonte mostra.

## 1ª execução com o prompt novo da fonte (n1o, eng-9010, 02/12/2026): PARADO `VALIDACAO_PENDENTE`
- Aprovação dele gravada (`config/ponte_prompts_aprovados.json`, hash `1237018a…`); o chamador executou **uma** vez (`n1o-fonte`): a Zapia gravou `estado: PARADO`, `codigo_parada: VALIDACAO_PENDENTE`, texto e citação vazios (resposta em 3 min, issue `RESP eng-9010`). Registro no `entrada`.
- **O prompt novo NÃO foi testado:** a parada veio antes da resposta do Notebook. A fonte nova tem 0 conferidas, 0 de conteúdo, 0 de ambiente.
- **O decisor mandou PARAR (`CODIGO_DESCONHECIDO`):** `VALIDACAO_PENDENTE` não está na lista fechada de códigos de ambiente (`SALVAR_FALHOU`, `CONTA_ERRADA`), e qualquer código fora dela vira DESCONHECIDO e para a amostra (desenho do E111). Não ampliei a lista sozinho.
- O canal de pergunta (`explicar_parada`) não ajuda: a Zapia não guarda registro da execução (E79, E109).
- **Hipótese (não provada):** o Notebook ou o Google pediu uma validação (verificação de conta ou de segurança) antes de aceitar a fonte. É autorrelato da Zapia (B) com um código só, sem texto de apoio.
- **Decisão dele (PTE-13):** tratar `VALIDACAO_PENDENTE` como ambiente (a amostra segue) ou manter como desconhecido (a amostra fica parada até alguém verificar a conta no Notebook).

## PTE-13 resolvido (02/12/2026, pedido dele "Resolver agora") e 1ª resposta da fonte nova (n1p)
- **Decisão aplicada:** `VALIDACAO_PENDENTE` entra em `CODIGOS_AMBIENTE` (`scripts/ponte_amostra_guardas.py`). Os freios aprovados por ele continuam: 3 paradas de ambiente seguidas param a amostra, 2 tentativas por comando esgotam, 12 execuções por dia, intervalo de 300 s; só o texto exato do código vale (variações viram DESCONHECIDO). Teste novo cobre classificação, as 3 seguidas, as tentativas esgotadas e que 1 parada deixa a amostra seguir. Mutantes: 22 de 22 mortos (o script de mutantes acompanha a lista nova).
- **Limite honesto:** não sei o que a validação pedia; tratar como ambiente faz a amostra seguir sem diagnóstico da causa. Se o código se repetir, o freio das 3 seguidas e das 2 tentativas para.
- **n1p-fonte (eng-9011, tentativa 2): CONFERIDA** com o prompt novo. A resposta veio com a citação ligada ao trecho (`citacao_trecho` preenchida) e o texto visível é só a pergunta (não revela os cinco princípios). É **1 conferida de 2 execuções** do prompt novo (1 parada de ambiente); n muito pequeno, autorrelato da Zapia (B). Não prova que o prompt resolve a falha de citação: faltam as outras execuções da amostra nova (n alvo 20).
