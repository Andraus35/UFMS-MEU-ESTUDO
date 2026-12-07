# Prompts ao Gemini Notebook para as normas da UFMS (Tutor, 07/12/2026)

Rascunho do Tutor, validado só quanto à forma por `scripts/notebook_prompt_validator.validar` (cada prompt retornou `PROMPT_ACEITO`; o validador **não** confere se o artigo citado existe). **Nada foi enviado ao Notebook**: a via N1X trabalha hoje com fonte em texto em `comandos/fontes/` e não transporta PDF (lote N1X-PDF, próxima sessão). Os prompts nomeiam a fonte e não trazem link (o validador recusa URL): a fonte precisa estar no Notebook antes do envio. Sem dado pessoal e sem texto de questão. Conteúdo das normas lido pelo Tutor em 07/12/2026 nos PDFs do Boletim Oficial da UFMS e no planalto.gov.br; "íntegra" = texto lido por extração.

Limites do formato: 5 campos de texto obrigatórios (`topico` até 120, `lacuna` até 400, `metodo` até 400, `exigencia_fonte` até 300, `formato_saida` até 300 caracteres), texto montado até 2000 caracteres; `exigencia_fonte` precisa de "não consta" e "cite/trecho"; `metodo` precisa de "pergunt".

## Ordem de envio

1 Estatuto, 2 Regimento Geral, 3 Código 496 (os três valem para os dois cargos); depois 324: 4 Res. 430 (Graduação), 5 IN 88 (Matrícula), 6 Res. 497 (Conduta), 7 Res. 1.035 (Pós), 8 Manual de Atos; por último o Decreto 9.283 (LG7b, cargos 523 e 324).

## Textos compartilhados (nos prompts 1 a 7 salvo onde indicado)

- FONTE: "Cite o trecho literal com o número do artigo; diga não consta nas fontes quando faltar; não use conhecimento externo."
- FS: "Quadro em texto simples seguido das perguntas numeradas e do gabarito comentado, sem resumo corrido."
- Método base: "Use só o documento anexado. Monte [QUADRO]. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."

## Prompts (campos exatos)

**1. Estatuto da UFMS (Res. 93-Coun/2021).** Fonte: Boletim pid 426373; confiança A para o texto-base de 2021; vigência atual C (alterações não verificadas).
- topico: "Estatuto da UFMS (Res. 93-Coun/2021): natureza, autonomia, órgãos e regime didático"
- lacuna: "Dominar o Tít. I (natureza jurídica, autonomia, finalidades e objetivos), o Tít. III (Conselho Universitário, Diretor, de Graduação, de Pesquisa e Pós, de Extensão, Assembleia, Reitoria) e o Tít. IV (ensino, coordenação de curso, pesquisa e extensão)."
- metodo: "Use só o Estatuto anexado. Monte quadro órgão, composição, competência e artigo. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."
- exigencia_fonte: FONTE; formato_saida: FS.

**2. Regimento Geral (Res. 137-Coun/2021, republicada).** Fonte: Boletim pid 441904; A para a republicação, vigência atual C.
- topico: "Regimento Geral da UFMS (Res. 137-Coun/2021, republicada): conselhos, reitoria, setorial e recursos"
- lacuna: "Dominar as competências dos Conselhos (Caps. I a V do Tít. II), da Reitoria, Pró-Reitorias e Agências, os colegiados e coordenações de curso (Tít. III) e os recursos (Tít. VII, Cap. II). Distinguir o que é do Regimento e o que é do Estatuto."
- metodo: "Use só o documento anexado. Monte quadro órgão, competência e artigo. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."
- exigencia_fonte: FONTE; formato_saida: FS.

**3. Código de Conduta Ética dos Servidores (Res. 496-COUN/2026).** Fonte: Boletim pid 593987 (íntegra, A). A Res. 426-Coun do edital canônico é o texto antigo, trocado pela retificação 168; a 496 revoga a Res. 123/2021.
- topico: "Código de Conduta Ética dos Servidores da UFMS (Res. 496-COUN/2026), não a Res. 426"
- lacuna: "Dominar condutas esperadas e vedadas por capítulo: relacionamento com o público, convívio, contratações, conflito de interesses (impedimento, suspeição, presentes, uso do nome da UFMS), sigilo, bens, redes sociais e autoria. A Res. 426 não é a fonte."
- metodo: "Use só o documento anexado. Monte matriz conduta, capítulo e artigo. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."
- exigencia_fonte: "Cite o trecho literal com o número do artigo; diga não consta nas fontes quando faltar; não use a Res. 426 nem conhecimento externo."
- formato_saida: FS.

**4. Res. 430-Cograd/2021 com alterações (Graduação, 324).** Fontes (4 PDFs): Res. 430 (id 445057), 1.053 (id 518236), 1.213 (id 564880), 1.471 (id 608252); texto de 918 caracteres. As alterações foram conferidas pelo orquestrador nos PDFs: 1.053-Cograd (15/03/2024; art. 87 e novo 88-A), 1.213-Cograd (24/06/2025; vigência em 02/03/2026; arts. 7, 8, 13, 18, 23-A, 23-B, 46, 61, 88 e 95, com revogação de incisos II, III, XIV e XV e §§ 11 e 12 do art. 18), 1.471-Cograd (25/08/2026; novos 92-A e 92-B e revogação do parágrafo único do art. 92). A 1.429-Cograd (Programa de Educação Digital) aparece só em busca e não parece alterar a 430. Não há consolidado oficial. Recomendado um segundo prompt, em outro envio, só para o texto-base (Caps. VI a XIX).
- topico: "Res. 430-Cograd/UFMS (Regulamento de Graduação) com alterações das Res. 1.053/2024, 1.213/2025 e 1.471/2026"
- lacuna: "Distinguir texto original e texto alterado: arts. 7, 8 par.1, 13, 18 (incisos I e X-A; pars. 1-A, 2, 3, 4, 7, 13; revogados incisos II, III, XIV, XV e pars. 11 e 12), 23-A, 23-B, 46 VIII, 61 X-XII, 87, 88, 88-A, 92-A, 92-B, 95 par.2."
- metodo: "Use só as fontes anexadas. Monte quadro artigo, redação vigente, resolução alteradora, data de vigência. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (prazos, percentuais, quantificadores)."
- exigencia_fonte: "Cite o trecho literal do artigo e a resolução de origem; diga não consta nas fontes quando faltar; não use conhecimento externo; marque 1.213 em vigor desde 02/03/2026."
- formato_saida: "Quadro em texto simples seguido das perguntas numeradas e do gabarito comentado ao final, sem resumo corrido."

**5. IN 88-Prograd/2025 (Matrícula, 324).** Fonte: Boletim id 547059; A para o texto-base, vigência atual C.
- topico: "Instrução Normativa 88-Prograd/2025: matrícula de ingressantes nos cursos de graduação"
- lacuna: "Dominar documentação geral e de vagas reservadas, declaração de pendência, fluxo e confirmação da matrícula, banca de verificação da autodeclaração, responsabilidades de candidatos e unidades, prazos e pendências."
- metodo: "Use só o documento anexado. Monte checklist documental e fluxo com prazos e responsáveis. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."
- exigencia_fonte: FONTE; formato_saida: FS.

**6. Res. 497-Coun/2026 (Conduta Estudantil, 324).** Fonte: Boletim id 593988 (íntegra, A).
- topico: "Res. 497-Coun/2026: Regulamento de Conduta Estudantil da UFMS"
- lacuna: "Dominar deveres do estudante, sanções disciplinares, classificação das infrações, correspondência entre infração e sanção, prescrição e procedimento previsto no regulamento."
- metodo: "Use só o documento anexado. Monte matriz infração, sanção, prescrição e artigo. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."
- exigencia_fonte: FONTE; formato_saida: FS.

**7. Res. 1.035-Copp/2025 (Pós-Graduação stricto sensu, 324).** Fonte: Boletim id 564874; A para o texto-base, vigência desde 01/01/2026; alterações não verificadas (C).
- topico: "Res. 1.035-Copp/2025: Regulamento da Pós-Graduação Stricto Sensu da UFMS"
- lacuna: "Dominar categorias de estudantes, admissão e matrícula (regular e especial), mobilidade, reingresso, renovação do vínculo, trancamento, regime especial, convalidação de créditos, qualificação, defesa, títulos e estágio de docência. Vigência desde 01/01/2026."
- metodo: "Use só o documento anexado. Monte quadro tema, regra, prazo e artigo. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."
- exigencia_fonte: FONTE; formato_saida: FS.

**8. Manual de Atos Oficiais da UFMS 2026 (324).** Fonte: PDF do ufms.br (81 páginas). O Tutor leu na íntegra as seções 9, 10 e 11 e quase por inteiro as 12.4 e 15; as seções 7, 8, 12.1, 12.3, 13 e 14 só pelo sumário, e o prompt as exclui de propósito.
- topico: "Manual de Atos Oficiais da UFMS 2026: alteração, retificação, revogação, consolidação, regimento e tratamento"
- lacuna: "Dominar as seções 9 (alteração e retificação), 10 (anulação, revogação, convalidação, tornar sem efeito), 11 (consolidação), 12.4 (Estatuto, Regimento, Regulamento) e 15 (pronomes de tratamento). Ignorar as demais seções."
- metodo: "Use só o documento anexado. Monte quadro conceito, regra de redação ou efeito e seção. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."
- exigencia_fonte: FONTE; formato_saida: FS.

**9. Decreto 9.283/2018 (LG7b).** Fonte: texto do planalto.gov.br; nenhum decreto alterador identificado (confiança B, não prova inexistência); as faixas de artigos vêm de resumo de ferramenta e devem ser conferidas no PDF antes de confiar.
- topico: "Decreto 9.283/2018 (Marco Legal de CT&I): ICT, parcerias, encomenda, contas e contratações"
- lacuna: "Quadro dos instrumentos: termo de outorga (art. 34), acordo de parceria PD&I (arts. 35-37), convênio PD&I (arts. 38-45), encomenda tecnológica (arts. 27-33), política de inovação da ICT (arts. 14-17), prestação de contas (arts. 47-60), contratação de P&D (arts. 61-70), importação (arts. 71-72)."
- metodo: "Use só o decreto anexado. Compare os instrumentos por finalidade, partes, forma e controle. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de instrumento, de prazo ou de órgão)."
- exigencia_fonte: "Cite o trecho literal com o número do artigo; diga não consta nas fontes quando faltar; não use conhecimento externo; avise se o anexo não trouxer decretos alteradores."
- formato_saida: "Quadro em texto simples por instrumento, seguido das perguntas numeradas e do gabarito comentado, sem resumo corrido."

## Para assinar e enviar (comando `enviar_prompt_notebook`)

Campos exigidos pelo esquema: `schema_version` "1.0", `origin` "tutor", `operation` "enviar_prompt_notebook", `destination` "notebook_estudo", `params` (só `prompt` e `prompt_sha256`, de `notebook_prompt_validator.preparar`), `idempotency_key`, `nonce`, `issued_at` e `signature`. Os comandos já executados pela via N1X (n1 a n1v) não trazem `signature`; quem os valida e como a Zapia os entrega ainda não foi lido: tarefa do lote N1X-PDF.

## Riscos

Texto vigente consolidado não confirmado para Estatuto, Regimento, IN 88 e Res. 1.035; 1.429-Cograd não aberta; Decreto 9.283 com decretos alteradores só pesquisados na web; sem os PDFs (ou o texto) no Notebook as respostas vêm sem fonte.
