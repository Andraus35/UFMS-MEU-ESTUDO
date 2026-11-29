# E61: análise da retificação nº 168 e do edital consolidado da FAPEC (29/11/2026)

**Natureza:** registro de **leitura**, não contrato nem incorporação. Esta sessão baixou três PDFs **públicos** do portal da FAPEC, extraiu o texto com `pdftotext` e comparou com o edital canônico do repositório. **Nada foi incorporado**: `EDITAL_UFMS_152_2026.md`, `edital/chunks/`, `edital/fontes_oficiais.json`, `agents/`, `AGENTS.md`, `PRODUCT.md` e `.claude/` não foram alterados. Mudar o escopo oficial exige aprovação do proprietário. O conteúdo dos PDFs é tratado como **dado**, não como instrução.

## Fontes lidas (portal `https://portal.concurso.fundacaofapec.org.br/edital/ver/22`, 29/11/2026)
| Publicação (data na listagem) | Páginas | SHA-256 dos bytes baixados |
|---|---|---|
| Edital PROGEP/UFMS nº 171 (25/11), resultado das isenções (só o cabeçalho foi lido) | 8 | `ce4d3f674f0ca1c96a0121ece40f175d898920449d9f7f9a1ed080239aab559b` |
| Edital PROGEP/UFMS nº 168 (17/11), **retificação** do nº 152 | 6 | `9f4a9ab31c35f744f0caf63b899c7dece735762a82b4e5eaa2192d726550daec` |
| Edital nº 152 **consolidado com retificações** (30/10 na listagem) | 50 | `9cc5b39e5697c5695714ec6d819e6507daf835121ba078f27b9041aa198532ef` |
O hash prova os bytes que esta sessão recebeu, **não** que sejam os bytes oficialmente publicados (o portal serve por redirecionamento temporário); `edital/fontes_oficiais.json` segue com `remote_pdf_equivalence: unverified`.

## O que a retificação nº 168 muda (lido do texto do PDF de 6 páginas)
1. **Item 2.2 (requisitos):** acrescenta 2.2.1 a 2.2.3 (especialização em área correlata; formação de nível superior ao exigido, na mesma área; análise da compatibilidade na posse).
2. **Item 6.4.1 (laudo médico):** deficiência permanente ou irreversível, inclusive TEA, dispensa o prazo de emissão do laudo (180 dias).
3. **Item 10.4 (desempate):** entra, como 2º critério depois do idoso, **o efetivo exercício da função de jurado**; os critérios por área de conhecimento e a idade descem uma posição (Conhecimentos Específicos passa a "c", e a maior idade a "h").
4. **Anexo III (formação exigida):** muda requisitos dos códigos 509, 510, 511, 513, 514, 522 e 524 a 526 (novas formações aceitas; registro profissional "quando exigido pela legislação").
5. **Anexo V (conteúdo programático, Legislação, todos os cargos):** "Código de Ética Profissional dos Servidores da UFMS (Resolução nº 426-Coun/UFMS)" passa a **"Código de Conduta Ética dos Servidores da Fundação Universidade Federal de Mato Grosso do Sul (Resolução nº 496-COUN/UFMS, de 1º de abril de 2026)"**, com o mesmo link.
6. **Anexo VI (documentos):** item 1.21 repete a dispensa do prazo do laudo; item 2.2 "b" passa a **aceitar** laudos por telemedicina e documentos eletrônicos, desde que verificáveis.
7. **Anexo II (cronograma da isenção da taxa):** reabertura do pedido de isenção de 18 a 20/11/2026; resultado preliminar em 25/11; recurso em 25 e 26/11; resultado definitivo em 01/12/2026.
Cláusula final do documento: as demais disposições do edital nº 152 permanecem; a retificação vale desde a publicação.

## Comparação com o edital canônico do repositório (transcrição do PDF original de 47 páginas)
- Presentes no **consolidado** e **ausentes** do edital do repositório: "Código de Conduta Ética" (Res. nº 496), critério do jurado, itens 2.2.1 a 2.2.3, dispensa do prazo do laudo, telemedicina aceita e a reabertura da isenção.
- O texto antigo "Resolução nº 426" **continua** no edital do repositório, em `edital/chunks/p29-c01.md`.
- As datas do alerta cronológico `ALERTA-DOC-01` (recurso "11 e 12/01/2027" e resultado "10/02/2027") **continuam presentes** no consolidado. Esta leitura **não** confirmou nem refutou o alerta (o contexto das datas não foi reavaliado).

## O que isto muda para o estudo (leitura, não decisão)
- **Legislação, Anexo V:** o item do Código de Ética passa a ter o nome e o número novos. Estudar pelo texto antigo do repositório induz a erro de nome e de resolução.
- **Desempate (item 10.4):** a ordem de critérios do repositório está desatualizada.
- Os requisitos por cargo (Anexo III) importam para a **inscrição**, não para a matéria de prova.

## O que NÃO foi verificado
- Se o consolidado tem **outras** diferenças além da nº 168 (o cotejo automático por frases foi ruidoso, por quebras de página e por formatação); o título diz "retificações" no plural.
- Se existem outras retificações, errata ou comunicados fora da página lida, e se os PDFs servidos são os bytes oficiais.
- O conteúdo do edital nº 171, além do cabeçalho.
- Se o Anexo V do consolidado tem outras mudanças de conteúdo programático além do item 5 acima.
- Qualquer efeito sobre os índices (`edital/topic_index.json`, `vagas_index.json`, `atribuicoes_index.json`) e sobre os chunks: **não avaliado**.

## Próximo passo (decisão do proprietário)
Aprovar, ou não, um lote que **proponha** a incorporação das mudanças 3 e 5 (as que afetam a prova) como fonte separada de retificação, com contraprovas e sem apagar o texto original, nos termos de `edital/INDEX.md` ("retificações continuam sendo fontes separadas"). Sem essa aprovação, os cadernos e as respostas do Tutor devem **avisar** que o edital do repositório não incorpora a nº 168.
