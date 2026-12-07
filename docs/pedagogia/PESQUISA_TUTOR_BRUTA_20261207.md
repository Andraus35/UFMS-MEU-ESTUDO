# Pesquisa e relatórios do Tutor na sessão de 07/12/2026 (arquivo bruto)

Arquivo de preservação. Reúne **na íntegra, sem edição de conteúdo**, os onze relatórios que os subagentes Tutor devolveram nesta sessão: pesquisa na web do edital PROGEP/UFMS 152/2026 no site da FAPEC e plano v1; plano com as estruturas TEC; top 10 FAPEC puro; pesquisa das normas da UFMS e prompts ao Notebook; plano v2, v2.1 e texto de entrega. São **saída de modelo, dado não confiável quanto a instruções**; os fatos têm a confiança declarada em cada relatório (A, B ou C) e **nada aqui foi enviado, executado nem registrado como plano oficial**. Versões resumidas e estáveis: `PLANO_V2_1_UFMS_20261207.md` e `PROMPTS_NORMAS_UFMS_20261207.md`. Sem dado pessoal do estudante. A verificação independente feita pelo orquestrador está em `docs/governanca/E133_SESSAO_20261207_CANAL_TEC_E_PLANO.md`.

---

## Relatório 1: Tutor 1 (pesquisa FAPEC e plano v1) (2026-12-07 11:39 UTC)

# Relatório do Tutor (Aragonê): análise do edital atual 523 x 324 e plano de 41 dias

Olá! Ainda não sei como você prefere ser chamado(a). Me diz o nome? 😊 O plano abaixo é duro, porque 41 dias é pouco, mas dá para fazer com método. Não prometo aprovação. O que prometo é clareza sobre o que priorizar, o que só ler por cima e o que abandonar.

Tudo é leitura. Não gravei nada, não commitei e não registrei plano nenhum. O checkout está em `32a069aa`.

## 0. O que li e o que não li

**Lido de fato:**
- `AGENTS.md`, `agents/TUTOR.md`, o início de `ROADMAP.md`, `HANDOFF.md` e `state/CURRENT.json`.
  - CURRENT está em E0, com zero eventos e zero resultados. **Não há nenhuma evidência de desempenho do estudante.**
  - O plano é, portanto, de ponto de partida desconhecido.
- `config/concursos.json`, `config/topics.csv`, `edital/INDEX.md`, `edital/fontes_oficiais.json` e `edital/retificacoes/manifest.json`.
- A RET-168 (p. 2 e 4), `rules/STUDY.md`, `docs/pedagogia/PLANO_DE_ESTUDOS_METODO_4_2_E_REVISAO_7_15_30.md` (inteiro) e `scripts/study_plan.py` (inteiro).
- O cotejo `docs/pedagogia/COTEJO_ESPECIFICOS_523_324_2026-11-04.md` (parte) e o início de `docs/especificacoes/S17_...`.
- Trechos do `PROTOCOLO_SIMULADOS_v1.4.md`.
- No `EDITAL_UFMS_152_2026.md`:
  - pp. 1–4 (trechos), 8–10 (prova, nota final, homologação), 12, 13 (cronograma) e 15/18 (quadro de vagas, via script);
  - p. 29 (conteúdo geral), pp. 35–36 (523) e p. 45 (324).

**Não li:**
- Os textos das normas citadas no Anexo V. Isso inclui Res. 430-Cograd, IN 88-Prograd, Res. 1.035-Copp, Res. 497-Coun, Res. 496-COUN, Estatuto, Regimento, Manual de Atos, Lei 14.133 e Lei 4.320. Os links estão no edital, em `boletimoficial.ufms.br`, e a Zapia precisa buscá-los.
- `PRODUCT.md` e o estado da arte.

**Skill `deep-research`:** não a invoquei, porque ela exige subagentes e minha sessão não tem a ferramenta de spawn. Fiz a pesquisa direto, com WebSearch, WebFetch e download dos PDFs oficiais por curl (o proxy não bloqueou nenhum host).

**Execução do `study_plan.py`:** rodei só em memória, via import, com parâmetros meus (início 07/12, descanso na sexta, fase final de 4 dias). Não gravei nada.

---

## 1. Edital atual: fontes FAPEC, retificações e divergências com o repositório

**Fontes consultadas (acesso em 07/12/2026).** A página oficial é <https://portal.concurso.fundacaofapec.org.br/edital/ver/22>. Confiança A para a listagem e para os PDFs baixados e lidos.

| Data | Documento na FAPEC | O que li | Efeito no estudo |
|---|---|---|---|
| 30/10 | "EDITAL PROGEP/UFMS Nº 152 – ABERTURA (CONSOLIDADO COM RETIFICAÇÕES)". PDF atual: 118 páginas, impressão SEI de 01/12/2026 14:19, sha256 `db728f0f…232a`. | Li inteiro por extração de texto, com comparação por diff. | Ver abaixo. |
| 17/11 | Nº 168, retificação (já adotada no repo, E1–E8). | Li as páginas 2 e 4 do repo. | E3 (desempate) e E5 (Código de Conduta Ética) afetam o estudo. |
| 25/11 | Nº 171, resultado da isenção. | Só o rótulo. | Nenhum. |
| **01/12** | **Nº 174, retificação do item 7 (PPIQ).** PDF de 2 páginas, sha256 `0af4b743…136f`. | Li inteiro. Troca "e" por "ou" na documentação de pertencimento étnico. | **Nenhum no estudo.** Não está no repo. |
| **01/12** | **Nº 176, resultado definitivo da isenção.** | Li as 2 primeiras páginas (o PDF tem 257). | Indeferidos devem pagar a taxa **até 07/12/2026**, senão são excluídos. Não está no repo. |

**Comparação do consolidado novo com o repositório.**
- Os programas do Anexo V do 523 e do 324 são **textualmente idênticos** ao canônico do repo (diff de palavras). As diferenças são só de layout, hifenização e o 1.21 e 2.2.b do Anexo VI, que já eram da RET-168.
- A tabela da prova (9.1), o mínimo de 50% (10.1), a regra de nota zero por área (10.2) e a data 17/01/2027 não mudaram.
- A linha do 523 no Anexo III traz a lista ampla de formações e a alternativa "qualquer superior + especialização em Gestão Pública (360 h)". Isso bate com o repo.
- No consolidado, o 10.4 aparece impresso com o texto antigo e o novo em sequência (provável artefato de edição). Vale o "Leia-se" da RET-168, com jurado em segundo lugar.
- O `ALERTA-DOC-01` persiste (recurso de heteroidentificação em 11 e 12/01/2027, antes do resultado de 10/02). Não afeta o estudo.

**Divergências e novidades a registrar pela engenharia (eu não gravei):**
1. O repo registra o consolidado como `3e2d0c56…`, 50 páginas e 641.511 bytes. A FAPEC hoje serve outro arquivo (`c5ad4c27…`, 118 páginas). Se for versão posterior, é retificação não catalogada.
2. As publicações **174 e 176** não estão em `fontes_oficiais.json` (o último check do repo é de 29/11).
3. `config/concursos.json` ainda marca `retificacoes_verificadas: false`, embora a RET-168 esteja adotada. O flag está desatualizado.
4. A listagem diz "Nº 152"; o repo registrou "N.º 001/2026" em 04/11 e 29/11. O rótulo mudou.
5. Não sei se o consolidado de 01/12 incorpora o Nº 174, porque foi impresso 10 minutos depois da assinatura dele. Não afeta o estudo.
6. Os bytes não foram comparados com o PDF institucional da UFMS. Equivalência segue não verificada.

**Confronto com fontes de terceiros (confiança C, sem peso normativo):**
- Gran Cursos, 31/10/2026, <https://blog.grancursosonline.com.br/concurso-ufms-edital-publicado-2026/amp/>: 154 vagas, taxas de R$ 120 a 150, etapa única.
- Valor Final fala em 95 vagas imediatas. Há divergência não resolvida e irrelevante para o plano.

**Conclusão (inferência):** **não há retificação nova que altere programa, prova ou data para o 523 e o 324**, além da RET-168.

### ⚠️ Alerta que precisa ser confirmado hoje
- Inscrições: 04/11 a 04/12. **Prazo final de pagamento: hoje, 07/12/2026** (Anexo II, p. 13). Boleto bancário apenas, nada de PIX (3.7 e 3.7.1).
- O cargo não pode ser alterado após o pagamento (3.9). Não dá para "inscrever no outro" agora.
- A divulgação das inscrições deferidas é em 16/12, com recurso em 16 e 17/12.
- **Pergunta 1:** você está inscrito(a) e pagou? Em qual cargo, ou nos dois?

---

## 2. Estrutura da prova, igual para os dois cargos

Fonte: item 9 (p. 8–10), item 10 e item 11, com a RET-168 E3 (confiança A).

| Item | Regra |
|---|---|
| Formato | Prova única, eliminatória e classificatória. 60 questões, 5 alternativas A–E com uma correta (9.1 e 9.18). |
| Duração | 4 h, incluindo o cartão de respostas (9.2). Só se sai após 2 h (9.24). |
| Data e turno | **Domingo 17/01/2027.** Nível superior (523) de manhã, portões às 8h. Nível médio (324) à tarde, portões às 14h. Chegar com 30 min de antecedência (1.4, 9.3, 9.4, 9.5). |
| Aprovação | Mínimo de 50% da pontuação máxima, ou seja, **50 pontos** (10.1). |
| Eliminação | **Nota zero em qualquer das 5 áreas** (10.2). Ausência elimina (9.6). |
| Classificação | Nota final em ordem decrescente (10.3). |
| Homologação | Só homologa até um teto por vagas: **29 vagas → 60 candidatos; 18 vagas → 53**. Quem passar do teto é eliminado mesmo com 50 pontos ou mais (11.1, 11.2 e 11.4). Isso inclui ampla concorrência, PcD e PPIQ. |
| Desempate (RET-168 E3) | a) idoso; b) **jurado**; c) Conhecimentos Específicos; d) Raciocínio Lógico; e) Português; f) Legislação; g) Inglês; h) maior idade. O canônico traz a ordem antiga, sem o jurado. O repo manda avisar a divergência. |

| Área | Questões | Pontos máx. | Pontos por questão | % da nota |
|---|---|---|---|---|
| Língua Portuguesa | 15 | 15 | 1,0 | 15% |
| Língua Inglesa | 5 | 5 | 1,0 | 5% |
| Legislação | 10 | 20 | 2,0 | 20% |
| Raciocínio Lógico | 10 | 20 | 2,0 | 20% |
| Conhecimentos Específicos | 20 | 40 | 2,0 | 40% |

Observações:
- **Não encontrei no edital desconto por erro.** A busca por "negativ", "penaliz" e "desconta" só achou usos alheios à prova. A única anulação citada é por marcação dupla ou ausente (9.21). Isso é uma inferência sobre ausência, não uma garantia: confirme no edital.
- **Nunca deixe questão em branco.**
- Os cargos: 523 é Analista, nível superior, 29 vagas, Campo Grande (Anexo III p. 15), R$ 5.215,39 (Anexo I p. 12). O 324 é Técnico, ensino médio completo, 18 vagas, Campo Grande (p. 18), R$ 3.181,39.
- Requisito do 523: superior nas áreas listadas **ou** qualquer superior mais especialização lato sensu em Gestão Pública (360 h). Confirme a sua elegibilidade.

---

## 3. Confronto de matérias, tópico a tópico

### 3a. Comuns aos dois cargos: Conhecimentos Gerais, Anexo V, p. 29, "Todos os cargos"
O texto é o mesmo. **40 questões e 60 pontos (60% da nota) usam um único programa.**

| Área | Conteúdo literal-chave |
|---|---|
| Português | Interpretação, gêneros, funções da linguagem, coesão e coerência; significação; ortografia e acentuação; classes de palavras; sintaxe; período composto; concordância; regência; crase; tempos e modos; colocação pronominal; pontuação. |
| Inglês | Compreensão de texto, cognatos, vocabulário e gramática "em nível funcional, como acessório à compreensão". |
| Legislação | CF/88 arts. 37 a 41; Lei 8.112/90; Lei 9.784/99; Decreto 9.283/18; Estatuto da UFMS (Res. 93-Coun/2021); Regimento Geral (Res. 137-Coun/2021); **Código de Conduta Ética dos Servidores (Res. 496-COUN, 01/04/2026)**, no lugar do antigo "Código de Ética Profissional, Res. 426" (RET-168 E5, confirmado no consolidado). |
| Raciocínio Lógico | Lógica proposicional, negação, equivalências, argumentação, diagramas e conjuntos; sequências, orientação espacial e temporal; contagem, combinatória, probabilidade, razão e porcentagem. |

Cuidado: o nome da resolução é **496**. Estudar a 426 é desperdício.

### 3b. Afins entre os específicos (interseção textual comprovada)
O cotejo do repo (`COTEJO_ESPECIFICOS_...`, OVL-01 a 07) diz que são **interseções textuais, não blocos equivalentes**. A profundidade difere. Minha leitura de p. 35–36 e p. 45 confirma isso.

| Tema comum | 523 (pp. 35–36) | 324 (p. 45) | Diferença de profundidade |
|---|---|---|---|
| LDB, Educação Superior | 4. CF art. 207 + Lei 9.394 Título V, Cap. IV | 1. Lei 9.394 Título V, Cap. IV | 523 acrescenta o art. 207. O 324 é subconjunto. |
| Manual de Atos Oficiais UFMS | 9. (junto com gestão documental, LAI, LGPD, Lei 14.129, segurança da informação) | 5. (só o Manual) | O 324 é subconjunto do 523 nesse item. |
| Lei 13.460/17 e atendimento | 10. Lei 13.460, carta de serviços, ouvidorias, conselhos | 8. Lei 13.460 (direitos e deveres), mais atendimento e comunicação interpessoal | O 523 é mais "norma". O 324 é mais "prática de atendimento". |
| Administração geral | 1. funções administrativas, modelos, direta e indireta | 7. funções administrativas, estruturas, eficiência, eficácia e efetividade, organização do trabalho | Interseção parcial. |
| Fluxograma, processos | 3. PDCA, Pareto, GUT, 5W2H, mapeamento, projetos | 7. "fluxogramas", noções de processos | Só o fluxograma é comum. |
| Comunicação, equipe | 5. comunicação, equipe, conflitos | 7 e 8. comunicação, equipe, conflitos | Interseção parcial. |
| Materiais e patrimônio | 7. estoques (ABC, ponto de reposição), bens | 9. recebimento, armazenamento, inventário, bens | O 523 aprofunda. O 324 é praticamente subconjunto. |

### 3c. Específicos só do 523 (10 blocos, 20 questões, 40 pontos)
- 2. Planejamento, governança e políticas públicas (SWOT, indicadores, Decreto 9.203/17, ciclo de políticas).
- 3. Qualidade, processos e projetos.
- 5. Gestão de pessoas e comportamento organizacional.
- 6. **Orçamento e administração financeira pública** (PPA, LDO, LOA, estágios da despesa, Lei 4.320/64 e LC 101/00).
- 8. **Licitações e contratos** (Lei 14.133/21).
- A parte "dura" do bloco 9: LAI (12.527), LGPD (13.709), Lei 14.129 e sistemas de informação.
- O núcleo de gestão pública do bloco 1: modelos patrimonialista, burocrático e gerencial, e Nova Gestão Pública.

### 3d. Específicos só do 324 (9 blocos, 20 questões, 40 pontos)
São 4 blocos de normas internas da UFMS, que só existem para este cargo:
- 2. Regulamento dos Cursos de Graduação (Res. 430-Cograd/2021).
- 3. Matrícula de ingressantes (IN 88-Prograd/2025).
- 4. Pós-graduação stricto sensu (Res. 1.035-Copp/2025).
- 6. Conduta Estudantil (Res. 497-Coun, 01/04/2026).

Mais a parte "comunicação interpessoal e atendimento acessível" do bloco 8.

O edital não distribui as questões por bloco. Qualquer nota de "peso por bloco" abaixo é inferência.

---

## 4. Peso e criticidade

### Fatos do edital
- Cada questão de Legislação, Raciocínio Lógico e Específicos vale **2 pontos**. Cada uma de Português e Inglês vale **1 ponto**.
- 60 pontos dos 100 estão em programa comum aos dois cargos.
- O desempate vai primeiro para Específicos, depois Raciocínio Lógico, Português, Legislação e Inglês.
- Há teto de homologados (60 para o 523, 53 para o 324). O corte real é por posição, não por 50 pontos. Não sei a nota de corte nem o número de inscritos. Só afirmo que o 50 é piso.

### Inferências minhas

| Área | Risco de eliminação (zero na área) | Alavancagem na classificação | Custo de aprendizado em 41 dias |
|---|---|---|---|
| Inglês (5 q) | **Chute puro: 0,8^5 = 33% de zerar.** Quem chuta sem estudar tem 1 chance em 3 de ser eliminado. | Baixa (5 pontos). | Muito barato. O edital diz que a gramática é "acessória". |
| Raciocínio Lógico (10 q) | 0,8^10 = 11% no chute puro. | **Alta**: 2 pontos por questão e desempata. | Médio-alto, mas é transferível. |
| Legislação (10 q) | 11% no chute puro. | **Alta**: 2 pontos por questão. Texto de lei é memorizável. | Médio-alto. Volume grande de textos. |
| Português (15 q) | 3,5% no chute puro. | Média: 1 ponto por questão, mas 15 questões e desempata. | Médio, é habilidade e exige prática contínua. |
| Específicos (20 q) | 1,2% no chute puro. | **Máxima**: 40% da nota e primeiro desempate técnico. | O 324 tende a ser mais barato (textos curtos e literais). O 523 tende a ser mais caro (leis grandes e orçamento). Inferência. |

A probabilidade de zerar é cálculo meu sobre chute puro com uma chance em cinco. Com algum conhecimento, cai muito.

**Conclusão estratégica (inferência):**
- Para **passar**, nenhuma área pode zerar. O piso de Inglês e de Raciocínio Lógico é o risco mais barato de neutralizar.
- Para **classificar**, a alavanca está em Específicos, Legislação e Raciocínio Lógico (80 pontos em 40 questões) e em não perder pontos fáceis de Português.
- Para quem faz os dois cargos, o **bloco geral rende duas vezes**, e por isso entra primeiro.

---

## 5. Perfil da banca FAPEC

A amostra identificada que consegui é **muito pequena**, e declaro isso.

**Amostra identificada:**
- FAPEC, concurso técnico-administrativo da UFMS, 2025. O nome do arquivo de homologação aponta para o Edital PROGEP/UFMS nº 98/2025. Foram 48 vagas de nível médio e superior, prova objetiva única de 60 questões, 100 pontos, 4 h, aplicada só em Campo Grande.
- Fonte: <https://concursos.estrategia.com/portal/concurso-ufms/amp/>, acesso em 07/12/2026. **Confiança B/C**: página de terceiro, e o número 98 vem só do nome do arquivo.
- Do edital de 2026 (confiança A): 5 alternativas, sem desconto por erro que eu tenha encontrado.

**O que não consegui.** Não abri nenhuma prova anterior nem gabarito. Os resultados de busca só indicavam que existem provas da FAPEC/UFMS indexadas, com Português em ortografia, acentuação, pontuação e tempos verbais (resumo de busca, confiança C, não li). **Não declaro padrão de banca nem estatística de incidência.** Sem amostra identificada (banca, ano e cargo), seria invenção.

**Ação recomendada:** a Zapia baixa 2 ou 3 provas anteriores da FAPEC de cargos equivalentes (os PDFs estão no portal da FAPEC). Aí eu analiso por banca, ano e cargo, e só então falo de estilo.

---

## 6. Plano de estudos: 41 dias (07/12/2026 a 17/01/2027)

### 6.1 O cálculo do tempo
- 07/12 (segunda) até 17/01 (domingo) são **41 dias corridos**, cálculo conferido. São 5 semanas e 6 dias. A data 17/01 foi reconfirmada no consolidado de 01/12.
- Proponho **descanso fixo na sexta-feira**: 11/12, 18/12, **25/12 (Natal)**, **01/01 (Ano Novo)**, 08/01 e 15/01. Assim o Natal e o Ano Novo viram descanso automaticamente, sem ajuste fora do padrão.
- Restam **35 dias de estudo**, incluindo 13, 14 e 16/01 (fase final).
- Horas totais por cenário:

| Cenário | Horas totais |
|---|---|
| 2 h/dia | ~70 h |
| 3 h/dia | ~105 h |
| 4 h/dia | ~140 h |

Os dois simulados (8 h) saem desse total.

### 6.2 Premissas que o estudante precisa confirmar
1. Inscrição e pagamento feitos? Em qual cargo ou em ambos? (urgência: hoje.)
2. Horas reais por dia: 2, 3 ou 4?
3. Dia de descanso: aceita sexta? (A decisão é sua, segundo o doc.)
4. O que já estudou e quando (campo `completed` do plano)? Acesso a TEC e Qconcursos funcionando?
5. Elegibilidade ao 523 (formação).
6. Nome preferido.

### 6.3 Método 4.2 como o harness define (sem inventar etapas)
Segundo o doc e o script, o 4.2 tem **só estas peças**:
- Ciclo de 7 dias contados do início do plano: **4 dias de teoria, 2 de revisão, 1 de descanso**.
- **Teoria:** tópicos novos, **no máximo 120 min por disciplina**, **disciplinas distintas no mesmo dia**, com **grifos e anotações curtos**. Eles servem de **insumo** da revisão.
- **Revisão da semana:** recuperação das anotações da semana mais questões (recuperação ativa). A semana é **dividida entre os dois dias**: primeira metade num, segunda metade no outro.
- **Revisão espaçada D+7, D+15 e D+30** a partir do primeiro estudo. Atividade: recuperação ativa com questões, tempo livre (decisão do Tutor). A revisão vai para o primeiro dia de estudo a partir do alvo.
- **Consolidação:** quando os tópicos acabam, os dias de teoria viram só revisões espaçadas e questões.
- **Fase final:** sem teoria, só recuperação ativa e questões.
- Simulados seguem o `PROTOCOLO_SIMULADOS_v1.4` (sem cadência fixa).

### 6.4 Ajustes que eu fiz ao padrão, cada um com evidência

| # | Ajuste | Evidência e justificativa |
|---|---|---|
| A1 | **Subdividi 3 tópicos do `topics.csv`** em duas sessões cada (Português, Legislação e Raciocínio Lógico em "a" e "b"). | No `topics.csv`, cada disciplina geral é **um** tópico, ou seja, uma sessão de ≤120 min. O programa da p. 29 é extenso demais para isso. Mantive o teto de 120 min por sessão. |
| A2 | **Mesclei 3 pares de blocos** na versão para os dois cargos: LDB (523-04 e 324-01), Manual de Atos (523-09 e 324-05) e Materiais (523-07 e 324-09). | O 324 é subconjunto textual do 523 nesses pares, como mostrei em 3b. Estudar duas vezes seria desperdício. Se o estudante fizer só o 324, os blocos voltam separados. |
| A3 | **Fase final de 4 dias (13, 14, 15 e 16/01)**, com a quinta, a sexta e o sábado sem teoria. Teoria nova só até 12/01. A sexta 15/01 é descanso. | O doc deixa `final_phase_days` em 0 até o Tutor propor. O prazo de 41 dias pede taper e dias sem conteúdo novo nos 2–3 dias finais. |
| A4 | **Dois simulados completos**: domingo 03/01 e domingo 10/01. | Sem cadência fixa no protocolo. Dois fechados a 14 e 7 dias da prova dão um diagnóstico com tempo para corrigir. É um ajuste de aplicação, não do método. |
| A5 | **D+30 só quando cabe.** | Ver 6.6. |
| A6 | **Orçamento de minutos nas revisões.** | O script anexa as revisões D+ sem tempo, em cima da sessão de teoria. Nos cenários de 2 h e 3 h, reduzo a sessão de teoria para 80–100 min e reservo 20–40 min para D+. O teto de 120 min continua respeitado. |

### 6.5 Ambiguidades do método e do script (não resolvi sozinho)
1. O `topics.csv` trata cada disciplina geral como um tópico só. O doc não diz como dividir o que excede 120 min. A subdivisão (A1) é decisão minha.
2. Para 180 min, o script usa 1 sessão de 120 e deixa 60 min sem destino. O doc só exemplifica 240 (2 sessões) e 60 (1 sessão).
3. As revisões D+ não têm tempo definido e se somam à teoria sem orçamento. É ambíguo qual cede (A6).
4. O doc diz que a fase final fica a cargo do Tutor com o humano. O script, na fase final, gira só `slots` tópicos por dia a partir do início da lista. Em 3 dias isso cobre 6 tópicos, e os outros ficam sem passagem. Ajustei à mão (6.6).
5. Feriados não são modelados. Resolvi com o descanso na sexta.
6. O doc não diz que questões usar nos dias de consolidação nem a cadência de simulados.
7. Não há meta semanal de questões presumida, pois o doc só aceita se o humano informar. Todas as quantidades abaixo são **sugestões do Tutor**, não metas do 4.2.

### 6.6 Calendário dia a dia
**Cenário de referência:** os dois cargos, 4 h por dia (2 sessões de teoria por dia). O script gerou o esqueleto; eu acrescentei os simulados e a fase final.

**Siglas:**
- **L-a** = CF arts. 37–41 + Lei 8.112
- **L-b** = Lei 9.784 + Dec. 9.283 + Estatuto + Regimento + Código de Conduta Ética (Res. 496)
- **RL-a** = lógica proposicional, negação, equivalências, argumentos e diagramas
- **RL-b** = sequências, relações, contagem, combinatória, probabilidade, razão e porcentagem
- **P-a** = interpretação, coesão, semântica, ortografia e acentuação
- **P-b** = classes, sintaxe, concordância, regência, crase, tempos e modos, pontuação
- **ING** = Inglês
- **LDB** = LDB + art. 207 (523-04 e 324-01)
- **DOC** = Manual de Atos, gestão de documentos e LAI/LGPD (523-09 e 324-05)
- **MAT** = materiais e patrimônio (523-07 e 324-09)
- **T** = teoria, até 120 min por disciplina, com grifos e anotações curtos
- **R-sem** = revisão da semana: recuperar as anotações e fazer questões
- **D+7, D+15, D+30** = revisão espaçada

| Data | Dia | Tipo | Sessões T (4.2) | Revisões D+ |
|---|---|---|---|---|
| 07/12 | seg | T | L-a; RL-a | (hoje: confirmar inscrição) |
| 08/12 | ter | T | P-a; L-b | |
| 09/12 | qua | T | RL-b; P-b | |
| 10/12 | qui | T | ING; LDB | |
| 11/12 | sex | descanso | | |
| 12/12 | sáb | R-sem | L-a, RL-a, P-a, L-b | |
| 13/12 | dom | R-sem | RL-b, P-b, ING, LDB | |
| 14/12 | seg | T | 523-10; 324-08 | D+7: L-a, RL-a |
| 15/12 | ter | T | DOC; 523-01 | D+7: L-b, P-a |
| 16/12 | qua | T | 324-07; MAT | D+7: P-b, RL-b |
| 17/12 | qui | T | 523-08; 324-02 | D+7: ING, LDB |
| 18/12 | sex | descanso | | |
| 19/12 | sáb | R-sem | 523-10, 324-08, DOC, 523-01 | |
| 20/12 | dom | R-sem | 324-07, MAT, 523-08, 324-02 | |
| 21/12 | seg | T | 523-06; 324-06 | D+7: 324-08, 523-10 |
| 22/12 | ter | T | 324-03; 523-02 | D+7: 523-01, DOC. D+15: L-a, RL-a |
| 23/12 | qua | T | 523-05; 324-04 | D+7: 324-07, MAT. D+15: L-b, P-a |
| 24/12 | qui | T | 523-03 | D+7: 324-02, 523-08. D+15: P-b, RL-b |
| 25/12 | sex | descanso (Natal) | | |
| 26/12 | sáb | R-sem | 523-06, 324-06, 324-03, 523-02 | D+15: ING, LDB |
| 27/12 | dom | R-sem | 523-05, 324-04, 523-03 | |
| 28/12 | seg | consolidação | | D+7: 324-06, 523-06 |
| 29/12 | ter | consolidação | | D+7: 324-03, 523-02. D+15: 324-08, 523-10 |
| 30/12 | qua | consolidação | | D+7: 324-04, 523-05. D+15: 523-01, DOC |
| 31/12 | qui | consolidação | | D+7: 523-03. D+15: 324-07, MAT |
| 01/01 | sex | descanso (Ano Novo) | | |
| 02/01 | sáb | R-sem (vazia) | | D+15: 324-02, 523-08 |
| **03/01** | dom | **SIMULADO 1** (523, 60 q, 240 min, manhã) | | |
| 04/01 | seg | consolidação: correção do S1 | | |
| 05/01 | ter | consolidação | | D+15: 324-06, 523-06 |
| 06/01 | qua | consolidação | | D+15: 324-03, 523-02. **D+30: L-a, RL-a** |
| 07/01 | qui | consolidação | | D+15: 324-04, 523-05. **D+30: L-b, P-a** |
| 08/01 | sex | descanso | | |
| 09/01 | sáb | R-sem (vazia) | | D+15: 523-03. **D+30: ING, LDB, P-b, RL-b** |
| **10/01** | dom | **SIMULADO 2** (324, 60 q, 240 min, tarde) | | |
| 11/01 | seg | consolidação: correção do S2. O ensalamento sai hoje (Anexo II). | | |
| 12/01 | ter | consolidação: **último dia de conteúdo**. Sem teoria nova. | | |
| 13/01 | qua | **fase final** | | ver abaixo |
| 14/01 | qui | **fase final** | | ver abaixo |
| 15/01 | sex | descanso | | |
| 16/01 | sáb | fase final leve | | ver abaixo |
| **17/01** | dom | **PROVA** | | |

**Simulados (A4):**
- Com os dois cargos, S1 (03/01) usa o formato do 523 (manhã, 8h–12h) e S2 (10/01) o do 324 (tarde, 14h–18h).
- Os 40 itens gerais de cada um medem os dois cargos. Faça um por cargo, sem obrigação de dois no mesmo dia.
- Se você só faz um cargo, os dois são desse cargo.
- Se não dispuser de 4 h no domingo, rotule como `simulado_parcial` (30 q em 2 h). O protocolo exige o rótulo e não permite chamar de equivalente.
- Não consultar nada durante. Corrigir depois. Um simulado não prevê classificação, e queda no segundo não prova fadiga.

### 6.7 Resposta ao pedido do coordenador: (a), (b) e (c)

**(a) Sessões do Método 4.2 por data.** Estão na coluna "Sessões T" e nas linhas R-sem do calendário acima.

**(b) Revisões D+7, D+15 e D+30 de cada bloco.** Estão na coluna "Revisões D+". Cada alvo foi calculado a partir do primeiro estudo e movido para o primeiro dia de estudo seguinte, como o script faz.

**(c) O que não cabe antes de 17/01/2027, o que foi comprimido e o que foi cortado** (cenário de referência):

1. **D+30 que realmente cabe como agendado:** só para os blocos estudados de 07 a 10/12. São L-a, RL-a, L-b, P-a, P-b, RL-b, ING e LDB. Eles têm D+30 em 06, 07 e 09/01.
2. **D+30 dos blocos estudados de 14 a 17/12** (523-10, 324-08, DOC, 523-01, 324-07, MAT, 523-08, 324-02). O alvo cai de 13 a 16/01, ou seja, na fase final. O script os joga em `unscheduled_reviews`. **Eu os cumpro dentro da fase final**, nesta ordem:
   - 13/01: 523-10, 324-08 e DOC.
   - 14/01: 523-01 e 324-07.
   - 16/01: MAT, 523-08 e 324-02.
   Os intervalos ficam entre D+28 e D+30 (fora o do dia 14, em D+29). **O intervalo foi preservado.**
3. **D+30 comprimido para um único passe final (13, 14 e 16/01), em torno de D+20 a D+23:** blocos estudados de 21 a 24/12 (523-06, 324-06, 324-03, 523-02, 523-05, 324-04, 523-03). O alvo cairia em 20 a 23/01, depois da prova, e é impossível. Não há D+30 para esses 7 blocos. Distribuição na fase final:
   - 13/01: 523-06 e 324-06.
   - 14/01: 324-03, 523-02 e 523-05.
   - 16/01: 324-04 e 523-03.
4. **Passes gerais da fase final**, para os blocos gerais que não tiveram D+30 na fase final: 13/01 faz L-a e RL-a, 14/01 faz P-a e L-b, e 16/01 faz RL-b e P-b.
5. **D+7 e D+15** de todos os blocos do cenário de referência **cabem**: nada foi cortado.
6. **Nada de conteúdo foi cortado no cenário de 4 h com os dois cargos.** A teoria nova termina em 24/12 e deixa 28/12 a 12/01 para consolidação, simulados e correção.

### 6.8 Cenários de 2 h e 3 h por dia

No script, 120 min e 180 min dão **uma** sessão de teoria por dia. No de 180, os 60 min extras eu uso para D+ e questões (A6).

**Os dois cargos, uma sessão por dia.** Ordem do script, com 22 dias de teoria:

| Data | Sessão |
|---|---|
| 07/12 | L-a |
| 08/12 | RL-a |
| 09/12 | P-a |
| 10/12 | L-b |
| 14/12 | RL-b |
| 15/12 | P-b |
| 16/12 | ING |
| 17/12 | LDB |
| 21/12 | 523-10 |
| 22/12 | 324-08 |
| 23/12 | DOC |
| 24/12 | 523-01 |
| 28/12 | 324-07 |
| 29/12 | MAT |
| 30/12 | 523-08 |
| 31/12 | 523-06 |
| 04/01 | 324-02 |
| 05/01 | 324-06 |
| 06/01 | 324-03 |
| 07/01 | 523-02 |
| 11/01 | 523-05 |
| 12/01 | 523-03 |

- **324-04 não é alcançado** (confirmado pelo script, `topics_not_reached`). Esse é o abandono consciente do cenário de 2 h para os dois cargos.
- Os dois últimos blocos (523-05 em 11/01 e 523-03 em 12/01) ficam sem D+7 nem D+15. Eu sugiro **não** fazer esses dois como bloco novo e usar o tempo em revisão de Legislação, Raciocínio Lógico e Português.
- D+30 cabe só para L-a, RL-a, P-a e L-b.
- D+7, D+15 e D+30 de vários blocos específicos caem na fase final e são absorvidos. Nesse cenário, a fase final de 3 dias úteis tem tempo para cobrir só uns 6 blocos em profundidade.
- **Minha recomendação franca: com 2 h por dia, não faça os dois cargos.** Escolha um.

**Só um cargo.** A primeira passagem (script, descanso sexta):

| | 523 (240 min) | 523 (120 min) | 324 (240 min) | 324 (120 min) |
|---|---|---|---|---|
| Gerais (7 blocos) | 07 a 10/12 | 07/12 a 16/12 | 07 a 10/12 | 07/12 a 16/12 |
| Específicos | 523-04: 10/12; 523-10: 14/12; 523-01: 15/12; 523-08: 16/12; 523-06: 17/12; 523-02: 21/12; 523-07: 22/12; 523-09: 23/12; 523-05: 24/12; 523-03: 28/12 | 523-04: 17/12; 523-10: 21/12; 523-01: 22/12; 523-08: 23/12; 523-06: 24/12; 523-02: 28/12; 523-07: 29/12; 523-09: 30/12; 523-05: 31/12; 523-03: 04/01 | 324-01: 10/12; 324-08: 14/12; 324-07: 15/12; 324-02: 16/12; 324-06: 17/12; 324-03: 21/12; 324-05: 22/12; 324-09: 23/12; 324-04: 24/12 | 324-01: 17/12; 324-08: 21/12; 324-07: 22/12; 324-02: 23/12; 324-06: 24/12; 324-03: 28/12; 324-05: 29/12; 324-09: 30/12; 324-04: 31/12 |
| Alcançados todos? | sim | sim | sim | sim |
| D+30 que cabe | só os gerais e o LDB | só 4 gerais | só os gerais e o LDB | só 4 gerais |

Em todos os casos, o que não tem D+30 recebe o passe final da fase final, como em 6.7.

Quem faz um cargo só tem, com 2 h, **o mesmo plano com mais folga de consolidação**. Isso é bem melhor que dois cargos com 2 h.

### 6.9 Triagem: o que priorizar, o que só passar por cima e o que abandonar
Critério: peso × criticidade × custo de aprendizado (inferência minha; o edital não pesa os blocos).

| Decisão | Itens | Justificativa |
|---|---|---|
| **Priorizar** | L-a e L-b (CF 37–41, Lei 8.112, Lei 9.784, Código de Conduta Ética Res. 496, Estatuto, Regimento). Raciocínio Lógico (lógica proposicional, negação, equivalências, conjuntos, razão e porcentagem, contagem básica). Português (interpretação, concordância, regência, crase, pontuação). 523: Lei 14.133, orçamento (Lei 4.320, LRF, ciclo), administração pública e governança. 324: as 4 normas internas da UFMS (Res. 430, IN 88, Res. 497, Res. 1.035). | 2 pontos por questão. Texto literal, alto retorno por hora. Os gerais servem aos dois cargos. |
| **Só passar por cima** | Decreto 9.283 (só definições). Lei 14.129 e LGPD (só conceitos). Ferramentas de qualidade (PDCA, Pareto, GUT, 5W2H): um passe curto, são decoreba barata. Gestão de projetos. Raciocínio Lógico: orientação espacial, figuras e sequências (praticar por questões, sem teoria longa). Português: formação de palavras e polissemia fina. Inglês: um passe de cognatos e estrutura de texto. | Baixo retorno por hora, ou retorno garantido com pouco tempo. |
| **Abandonar conscientemente** | Decorar prazos e limites numéricos finos da Lei 14.133 e do Decreto 9.283 além dos conceitos. Gramática profunda de Inglês (o edital diz "acessória"). No cenário de 2 h com os dois cargos: o bloco 324-04 inteiro e o 523-03 como bloco novo. | Mais custo que retorno. |

Não abandono nenhuma **área** inteira, porque a regra de nota zero por área elimina.

Distribuição de tempo sugerida, como orientação (inferência, sem estatística):
- gerais, cerca de 50 a 55% das horas;
- específicos, cerca de 35 a 40%;
- simulados e correção de erros, cerca de 10%.

### 6.10 Concorrer aos dois cargos

**O que o edital permite:**
- O item 3.22 permite mais de uma inscrição, com a escolha por conta do candidato, "observando os horários de aplicação das provas".
- O 3.6.2 trata de várias inscrições no mesmo período de aplicação: paga-se cada uma e faz-se só uma delas.
- Os dois cargos são de períodos diferentes (manhã para o 523 e tarde para o 324), então o 3.6.2 **não** os obriga a escolher.
- Taxas: R$ 150 (superior) e R$ 120 (médio), p. 2.
- Inscrições encerradas em 04/12. Só vale quem já se inscreveu.

**Conflito de turnos:** não há sobreposição formal. Portões às 8h e às 14h, prova de 4 h.
- Inferência: se o início da manhã for às 8h, o fim fica em torno de 12h. Portanto, há um intervalo de cerca de 2 horas entre as duas provas.
- Os locais e horários saem no ensalamento de **11/01/2027**.
- Confirme que os dois locais são compatíveis (a escolha de município foi feita na inscrição). O item 9.24 impede sair da prova antes de 2 h.

**Veredito do Tutor (inferência):** fazer as duas provas no mesmo dia é possível, mas cansa. Os 40 itens gerais valem para os dois cargos, então o estudo de 60% da nota é compartilhado. O custo extra é só o conteúdo específico do outro cargo.
- Com 4 h por dia: dá para os dois, como no calendário.
- Com 3 h por dia: dá, mas você sacrifica Português e Inglês.
- Com 2 h por dia: escolha um cargo.

**Se for um cargo só, qual?** Não tenho evidência de nota de corte nem de inscritos para decidir. Os fatores que o edital mostra:
- O 324 tem 18 vagas e teto de 53 homologados, e o 523 tem 29 e 60.
- O 324 tem normas internas curtas e literais.
- O 523 tem leis grandes e orçamento.
- A decisão depende da sua formação, do seu histórico e da sua afinidade, que não tenho.

### 6.11 Cadernos TEC e Qconcursos por bloco
**Aviso:** não sei se as plataformas têm questões suficientes para cada filtro. A Zapia ou você confere o que existe. Não copio texto de questão. As quantidades são sugestões minhas, não metas do 4.2.

**Filtros-base:** múltipla escolha de 5 alternativas (formato da prova, 9.18). Banca FAPEC, se houver. Nível superior para o 523 e médio para o 324. Se sobrarem poucas questões (por exemplo, menos de 30), tirar a banca e manter assunto e nível. Como o edital (1.9) só avalia a legislação vigente até a publicação, descarte questões sobre legislação posterior.

| Bloco | Plataforma | Filtro de assunto | Quantidade sugerida por caderno | Por quê |
|---|---|---|---|---|
| L-a, L-b | TEC ou Qconcursos | Direito Constitucional (arts. 37–41); Lei 8.112; Lei 9.784. Para Estatuto, Regimento e Código de Conduta, **só se existir** questão da própria UFMS ou da FAPEC. | 15 a 20 por revisão | 2 pontos por questão. |
| RL-a, RL-b | idem | Lógica proposicional, equivalências, conjuntos, probabilidade, combinatória | 15 a 20 | O treino é a prática. |
| P-a, P-b | idem | Interpretação de texto; concordância; regência; crase; pontuação | 15 a 20 | 15 questões na prova. |
| ING | idem | Interpretação de texto em inglês, nível funcional | 8 a 10 | Protege contra nota zero. |
| 523-01 a 523-10 | idem | Por bloco: administração pública; governança e políticas públicas; Lei 14.133; orçamento público; Lei 13.460, etc. | 15 por bloco | Primeira recuperação ativa do bloco. |
| 324-02, 324-03, 324-04, 324-06 | Qconcursos e TEC, **se houver** | Provavelmente há pouca questão pública sobre as normas internas da UFMS. Procure por banca FAPEC e UFMS. | Se faltar, a Zapia gera questões a partir do texto da norma, **por enunciado reformulado e gabarito conferido** (regras 9 e 15 do TUTOR). | O risco é o aluno estudar sem prática. |
| LDB, DOC, MAT, Lei 13.460 | idem | Lei 9.394 Título V Cap. IV; atos oficiais; materiais e patrimônio; Lei 13.460 | 10 a 15 | Servem aos dois cargos. |
| Simulados | idem | Prova completa na proporção do edital: 15 Português, 5 Inglês, 10 Legislação, 10 Raciocínio Lógico, 20 Específicos | 60 questões em 240 min | O protocolo exige composição proporcional. |

Se a composição não puder ser reproduzida, classifique como `simulado_parcial` (obrigação do protocolo).

### 6.12 Regras de ajuste semanal (valem para qualquer cenário)
Reavalio todo domingo, com evidência. Antes de concluir algo sobre um bloco, declaro o n. Com menos de ~10 questões por bloco, não faço diagnóstico por bloco, só sugestão de caderno focado. Os limiares abaixo são **hipóteses minhas**, não dados do edital.

1. **Atraso de um dia ou mais.** Corte na ordem: (a) blocos de prioridade baixa (523-03, 523-05, 324-04); (b) D+15 dos blocos de baixa prioridade; (c) depois o D+7 deles. **Nunca cortar:** o descanso, o D+7 dos gerais, os dois simulados e a fase final.
2. **Erro concentrado em um bloco**, medido com questões inéditas e não repetidas: antecipo uma revisão focada. Registro a justificativa.
3. **Acerto em questão repetida** não conta como retenção (regra 5 do TUTOR).
4. **Depois do S1 (03/01)**, o domingo 04/01 vira correção do simulado. O que o simulado mostrar vira prioridade nas consolidações de 05 a 12/01. Cada ajuste vai com justificativa e evidência.
5. **Fase final:** sem teoria nova. Só recuperação ativa e questões, como no doc. Na véspera (16/01), logística: documento original com foto, caneta esferográfica transparente preta ou azul, local do ensalamento, chegada 30 min antes (9.4, 9.8 a 9.10, 9.13). Sono e descanso.

---

## 7. Limites e incertezas
- **Nenhum dado do estudante.** CURRENT em E0, zero resultados. O plano parte do zero. Se você já estudou algo, me diga o quê e quando, para eu usar como `completed` e ajustar.
- **Inscrição e pagamento não confirmados.** O prazo vence hoje.
- **Nota de corte e concorrência:** não encontrei dados. Só sei os tetos de homologação (60 e 53) e o piso de 50 pontos.
- **Perfil da banca:** sem amostra aberta. Preciso das provas anteriores baixadas pela Zapia.
- **Normas da UFMS:** não li os textos. Não afirmo conteúdo sobre elas além do que o edital cita. A Zapia precisa baixá-las no Boletim Oficial.
- **Equivalência dos PDFs.** O consolidado e a RET-168 são os que o portal da FAPEC serve hoje, com hash que prova bytes, não que sejam os oficiais da UFMS. Há um consolidado novo (118 páginas) que o repo não conhece. O ideal é a engenharia catalogá-lo.
- **Peso por bloco específico:** o edital não informa. É inferência minha.
- **Probabilidades de zerar:** são cálculos meus (chute puro, 1 em 5). Não são dado do edital.
- **Método 4.2 e D+7/15/30:** sem estudo controlado que prove a eficácia (o próprio doc declara). O plano é uma proposta calculada, não previsão de desempenho.
- **Fontes de terceiros** (Gran Cursos, Estratégia, Valor Final): confiança C, usadas só como contexto.
- **Pontos ambíguos do método:** listados em 6.5.
- Não persisti nada e não enviei mensagem a ninguém.

**Próximo passo concreto, ainda hoje:** confirmar a inscrição e o pagamento, escolher o cenário de horas (2, 3 ou 4) e o dia de descanso (sexta?), e me dizer como prefere ser chamado(a). Depois disso eu fecho o calendário do seu cenário e emito os comandos de caderno à Zapia. 💪

---

## Relatório 2: Tutor 1 (pesquisa FAPEC e plano v1) (2026-12-07 11:56 UTC)

## Complemento do Tutor: calendário final (dois cargos, 4 h ou mais, descanso aos domingos) e pedidos à Zapia para o TEC

Oi! 😊 Seguimos sem o seu nome, então me diz como prefere ser chamado(a). Premissas aceitas: inscrito(a) e pago(a) nos dois cargos, 4 h ou mais por dia, descanso aos domingos, formação do 523 atendida, plano a partir do zero. Nada foi gravado no repositório.

**Lido nesta rodada:**
- `config/zapia_catalogo/` (só `tec_listar_cadernos.txt` e `notebook_listar.txt`);
- `docs/governanca/E49_CANAL_ENGENHARIA_ZAPIA.md`, E53 e E132;
- `scripts/canal_engenharia.py` (a lista fechada e os filtros de resposta);
- `scripts/canal_pergunta.py` (veja o item 0);
- `docs/especificacoes/S16_ROTINA_ESTUDO_TOP10_UFMS_2027.md`.

Reexecutei o `study_plan.py` só em memória, com descanso no domingo.

---

### 0. Achados que mudam como os pedidos ao TEC devem ser feitos

1. **O `canal_pergunta.py` não serve para TEC.** Ele só aceita a operação `explicar_parada` sobre comandos N1, sem abrir TEC nem site. Não há pergunta livre no canal (E132).
2. **O canal só tem duas operações de TEC, e nenhuma lê "guia de estudo".**
   - `tec_listar_cadernos`: sem parâmetros; hook fixo `TEC`, campainha `TEC eng-NNNN`.
   - `tec_estrutura_caderno`: `params.caderno_id` numérico de 3 a 12 dígitos; hook `ENG`, campainha `ENG eng-NNNN`.
   - Fora da lista, a Zapia recusa com `OPERACAO_FORA_DA_LISTA`.
3. **A listagem não devolve o id do caderno.** O procedimento diz só "caderno N" com o título e `| n questões`, no máximo 49 itens. Para pedir a estrutura é preciso o id numérico de cada caderno, que aparece na URL dele no TEC (não é credencial). Quem fornece é o proprietário, em conversa com o orquestrador. Isso não é comando de terminal.
4. **Filtros da resposta.** Em operações `tec_*`, o validador recusa a resposta inteira se qualquer item tiver `acert*`, `errou`, `gabarito*`, `desempenho`, `nota(s)`, `percentual` ou `resultado(s)`.
   - Por isso peço **contagens absolutas**, e os percentuais eu calculo depois.
   - Itens com no máximo 50 por resposta, valor até 300 caracteres e rótulo até 80. URLs só de `tecconcursos.com.br`.
   - O motivo do pedido precisa ser **descritivo, nunca imperativo** (lição da `eng-0003`), com até 300 caracteres e sem tags.
5. **Limites da estrutura.** A resposta traz títulos, ids, filtros da tela e contagem. Não traz texto de questão, comentário, gabarito nem metadado por questão (ano e cargo de cada questão).
   - Meu perfil de banca ficará limitado a **composição da amostra filtrada**, como a S16 já fixa (S16-R3 e P2).
   - Não haverá tendência histórica da FAPEC.
6. **Autorrelato.** Tudo que a Zapia devolver é confiança B (autorrelato, E49). Já houve 2 ativações perdidas em 6 envios; nesse caso reenvie o sinal.
7. **Ainda sem as bases pedidas.** Segundo a S16, o proprietário já recebeu duas amostras preliminares (modalidade 1 e modalidade 2), mas elas não estão versionadas, os números não foram verificados e há divergência não reconciliada nos específicos do 523 (137 contra 187). Não as usei como dado.

---

### (a) Calendário final, 07/12/2026 a 17/01/2027

**Parâmetros:**
- início em 07/12 (segunda);
- descanso fixo aos **domingos** (13/12, 20/12, 27/12, 03/01 e 10/01);
- 4 sessões de teoria (segunda a quinta), 2 de revisão (sexta e sábado) e 1 de descanso por ciclo;
- fase final de 4 dias, 13 a 16/01 (qua a sáb);
- última teoria nova em 12/01 (na prática, a teoria acaba em 24/12);
- prova no domingo, 17/01.

**Tempo diário:** o script só reconhece 2 sessões de teoria de 120 min a partir de 240 min, e isso vale também para 5 h. Quem tem mais de 240 min usa a folga em questões e nas revisões D+, não em sessão de teoria extra.

**Siglas** (as mesmas do relatório anterior):
- L-a, L-b = Legislação, partes a e b
- RL-a, RL-b = Raciocínio Lógico, partes a e b
- P-a, P-b = Português, partes a e b
- ING = Inglês
- LDB = LDB e art. 207 (523-04 e 324-01)
- DOC = Manual de Atos e gestão documental (523-09 e 324-05)
- MAT = materiais e patrimônio (523-07 e 324-09)
- T = teoria, até 120 min por disciplina, com grifos e anotações curtos
- R1 e R2 = os dois dias de revisão da semana: recuperar as anotações e fazer questões
- D+7, D+15, D+30 = revisões espaçadas

**Mudanças em relação ao calendário anterior:**
- **Natal (sexta 25/12) e Ano Novo (sexta 01/01) viram dias de revisão, não de teoria.** Com descanso no domingo, ambos caem em dias R1.
- **Carga reduzida nesses dois dias, em cerca de metade.**
  - Mantenho todas as recuperações e todos os D+ agendados, e corto só as questões extras.
  - Em 25/12 são 4 recuperações e 2 D+15. Em 01/01 são só 2 D+15.
  - É um ajuste meu: o doc do método não trata feriado, e não há evidência de que dia mais leve atrapalhe.
- **Simulados: sábados 02/01 e 09/01.** Os domingos não servem (descanso).
  - Sábado exige 4 h seguidas e o domingo seguinte é de descanso, o que dá folga de recuperação.
  - A correção fica na **segunda útil seguinte**: 04/01 e 11/01. Domingo não conta.
  - A sexta 01/01 é leve para o simulado de 02/01 chegar descansado.

| Data | Dia | Tipo | Sessões T (4.2) | Revisões D+ |
|---|---|---|---|---|
| 07/12 | seg | T | L-a; RL-a | |
| 08/12 | ter | T | P-a; L-b | |
| 09/12 | qua | T | RL-b; P-b | |
| 10/12 | qui | T | ING; LDB | |
| 11/12 | sex | R1 | recuperar L-a, RL-a, P-a, L-b e fazer questões | |
| 12/12 | sáb | R2 | RL-b, P-b, ING, LDB | |
| 13/12 | dom | descanso | | |
| 14/12 | seg | T | 523-10; 324-08 | D+7: L-a, RL-a |
| 15/12 | ter | T | DOC; 523-01 | D+7: L-b, P-a |
| 16/12 | qua | T | 324-07; MAT | D+7: P-b, RL-b |
| 17/12 | qui | T | 523-08; 324-02 | D+7: ING, LDB |
| 18/12 | sex | R1 | 523-10, 324-08, DOC, 523-01 | |
| 19/12 | sáb | R2 | 324-07, MAT, 523-08, 324-02 | |
| 20/12 | dom | descanso | | |
| 21/12 | seg | T | 523-06; 324-06 | D+7: 324-08, 523-10 |
| 22/12 | ter | T | 324-03; 523-02 | D+7: 523-01, DOC. D+15: L-a, RL-a |
| 23/12 | qua | T | 523-05; 324-04 | D+7: 324-07, MAT. D+15: L-b, P-a |
| 24/12 | qui | T | 523-03 | D+7: 324-02, 523-08. D+15: P-b, RL-b |
| **25/12** | sex | R1, **carga ~50% (Natal)** | 523-06, 324-06, 324-03, 523-02 | D+15: ING, LDB |
| 26/12 | sáb | R2 | 523-05, 324-04, 523-03 | |
| 27/12 | dom | descanso | | |
| 28/12 | seg | consolidação (só D+ e questões) | | D+7: 324-06, 523-06 |
| 29/12 | ter | consolidação | | D+7: 324-03, 523-02. D+15: 324-08, 523-10 |
| 30/12 | qua | consolidação | | D+7: 324-04, 523-05. D+15: 523-01, DOC |
| 31/12 | qui | consolidação | | D+7: 523-03. D+15: 324-07, MAT |
| **01/01** | sex | consolidação, **carga ~50% (Ano Novo, véspera do S1)** | | D+15: 324-02, 523-08 |
| **02/01** | **sáb** | **SIMULADO 1**: 523, 60 q, 240 min, de manhã | | |
| 03/01 | dom | descanso | | |
| **04/01** | seg | correção do S1 (análise por área e por bloco) | | |
| 05/01 | ter | consolidação | | D+15: 324-06, 523-06 |
| 06/01 | qua | consolidação | | D+15: 324-03, 523-02. **D+30: L-a, RL-a** |
| 07/01 | qui | consolidação | | D+15: 324-04, 523-05. **D+30: L-b, P-a** |
| 08/01 | sex | consolidação | | D+15: 523-03. **D+30: P-b, RL-b.** **D+30 de ING e LDB antecipado** (alvo 09/01, feito em D+29, porque 09/01 é o simulado) |
| **09/01** | **sáb** | **SIMULADO 2** | | |
| 10/01 | dom | descanso | | |
| **11/01** | seg | correção do S2. Ensalamento divulgado (Anexo II). | | |
| 12/01 | ter | remediação dos erros dos simulados. **Último dia de conteúdo.** | | |
| **13/01** | qua | **fase final** | | ver abaixo |
| **14/01** | qui | **fase final** | | ver abaixo |
| **15/01** | sex | **fase final** | | ver abaixo |
| **16/01** | sáb | **fase final leve** | | ver abaixo |
| **17/01** | dom | **PROVA** | | |

**Simulados (protocolo v1.4):**
- **S1, 02/01:** formato do 523, manhã, 8h às 12h, como diagnóstico de prova.
- **S2, 09/01:** duas opções.
  - **(i)** formato do 324, tarde, 14h às 18h.
  - **(ii)** ensaio combinado: 523 de manhã e 324 à tarde, com dois ids e um `combined_session_id`, sem somar as notas.
  - Escolho a (ii) só se o S1 correu sem sinal de esgotamento. É a rotina real do dia 17/01, com domingo de descanso depois.
  - Se houver dúvida, a (i). O protocolo diz que o ensaio combinado é opcional e que uma queda no segundo não prova fadiga.
- Sem consultar nada durante. Se ficar abaixo de 4 h, rotular como `simulado_parcial`.
- Os 40 itens gerais de cada simulado medem os dois cargos.

**Fase final, 13 a 16/01.** Nenhum conteúdo novo. Só recuperação ativa com questões.

| Dia | D+30 de cycle 1, exatamente no alvo | Passe único do cycle 2 (D+23, no lugar do D+30) | Passe geral |
|---|---|---|---|
| 13/01 qua | 523-10, 324-08 | 523-06, 324-06 | L-a, RL-a |
| 14/01 qui | DOC, 523-01 | 324-03, 523-02 | P-a, L-b |
| 15/01 sex | 324-07, MAT | 523-05, 324-04 | RL-b, P-b |
| 16/01 sáb (leve, 2 a 3 h) | 523-08, 324-02 | 523-03 | ING, LDB |

No dia 16/01 também entra a logística: documento original com foto, caneta esferográfica transparente preta ou azul, local do ensalamento, chegada 30 min antes (9.4, 9.8 a 9.10, 9.13 do edital), e sono.

**Revisões que não cabem, o que foi comprimido e o que foi cortado:**

| Item | Situação |
|---|---|
| D+7 e D+15 de todos os blocos | **Cabem.** Nada cortado. |
| D+30 dos blocos de 07 a 10/12 (L-a, RL-a, L-b, P-a, P-b, RL-b, ING, LDB) | **Cabem** em 06 a 09/01. ING e LDB foram antecipados em um dia (D+29), por causa do S2. |
| D+30 dos blocos de 14 a 17/12 (523-10, 324-08, DOC, 523-01, 324-07, MAT, 523-08, 324-02) | O script os joga em "absorvidos". Aqui **caem exatamente em 13, 14, 15 e 16/01**, dentro da fase final. Cumpridos como D+30 de verdade. |
| **D+30 dos blocos de 21 a 24/12 (523-06, 324-06, 324-03, 523-02, 523-05, 324-04, 523-03)** | O alvo cairia de 20 a 23/01, depois da prova. **Cortado.** Substituído por **um passe único em D+23**, na fase final. É o único D+ comprimido, e é o preço de 41 dias. |

Total de D+30 cortados: 7 blocos. Nada de conteúdo foi cortado.

---

### (b) Pedidos estruturados à Zapia, um por operação, pelo canal de engenharia

Como usar: cada pedido é um JSON de `scripts/canal_engenharia.py` (`montar_pedido(id, operacao, params, motivo)`). O orquestrador calcula o `pedido_sha256`, grava em `comandos/engenharia/pedidos/` do `entrada` e abre a issue de campainha. Validei os textos abaixo em memória com `montar_pedido` e todos passaram. Usem o próximo id livre.

**Pedido 1 (hook TEC, campainha `TEC eng-NNNN`): listar os cadernos.**
- `operacao`: `tec_listar_cadernos`
- `params`: `{}`
- `motivo`: "Inventario dos cadernos e guias da conta TEC (titulo e total de questoes) para localizar os cadernos de FAPEC e UFMS dos cargos 523 e 324 antes de pedir a estrutura de cada um; so leitura"
- **O que preciso saber da resposta:**
  - quais cadernos têm FAPEC, UFMS, 523, 324, matéria ou ano no título;
  - o total de questões de cada um;
  - se os guias de estudo aparecem nessa lista;
  - se a lista bateu no teto de 49, porque aí pode estar truncada.
- **Quando:** hoje. O gerais precisam estar no caderno até **11/12** (primeira revisão R1).

**Pedidos 2 a N (hook ENG, campainha `ENG eng-NNNN`): estrutura de cada caderno selecionado.** Um pedido por caderno, `operacao` = `tec_estrutura_caderno`, `params` = `{"caderno_id": "<id numérico, de 3 a 12 dígitos>"}`. Os ids vêm do proprietário, com base na lista do Pedido 1. A ordem de prioridade é:

| # | Caderno | `motivo` (descritivo, até 300 caracteres) | Prazo para o plano |
|---|---|---|---|
| 2 | Caderno exclusivo FAPEC do **523** (modalidade 1 da S16) | "Estrutura do caderno exclusivo FAPEC do cargo 523: materia, assunto e subassunto com contagem absoluta de questoes por no e filtros aplicados (banca, ano, cargo, orgao); percentuais calculados depois no repositorio privado" | gerais até 11/12; específicos 523 até 18/12 |
| 3 | Caderno exclusivo FAPEC do **324** | "Estrutura do caderno exclusivo FAPEC do cargo 324: materia, assunto e subassunto com contagem absoluta de questoes por no e filtros aplicados (banca, ano, cargo, orgao); percentuais calculados depois no repositorio privado" | específicos 324 até 18/12 |
| 4 | Guia TEC do **523**, se existir como caderno com id | "Estrutura do guia de estudo TEC do cargo 523 (caderno ou guia da lista): materia, assunto e subassunto com contagem absoluta de questoes por no e filtros do guia, para aprofundar os mesmos assuntos com amostra maior" | 18/12 |
| 5 | Guia TEC do **324** | idem, trocando 523 por 324 | 18/12 |
| 6 em diante | Outros cadernos FAPEC por matéria (Português, Legislação, Raciocínio Lógico, Inglês), se existirem | "Estrutura do caderno FAPEC de <matéria>: assunto e subassunto com contagem absoluta de questoes e filtros aplicados" | conforme chegarem |

**O que cada resposta deve entregar (o que vou conferir):**
- título do caderno e total de questões;
- filtros aplicados (banca, ano, cargo, órgão, escolaridade), como texto da tela;
- árvore matéria > assunto > subassunto, com contagem absoluta por nó e o nó-pai identificado (para eu usar só as folhas);
- ids dos nós, quando a tela mostra.
- Nada de texto de questão, comentário, gabarito, acertos ou notas (o validador recusa).

**Limites do que os pedidos conseguem e como contornar:**
- **Árvore grande.** Pode passar de 50 itens, e o canal não tem paginação nem subárvore.
  - Se a resposta vier truncada (a Zapia pode dividir em `relato 1`, `relato 2`, mas só até 50 itens), o proprietário pode, **no próprio TEC**, criar cadernos menores filtrados por matéria e passar os ids. Decisão dele; não é comando de terminal.
- **Guias de estudo.** Não existe `tec_listar_guias` nem `tec_estrutura_guia`.
  - **Tentativa sem mudar contrato:** se o guia aparecer na lista do Pedido 1 como caderno, vale tentar o Pedido 4 com o id dele. Se vier `PARADO` com motivo, aprendemos o limite.
  - **Se o guia não for um caderno,** é preciso uma **operação nova**. Isso é emenda em `canal_engenharia.py` ou novo hook fixo por operação (variante 2 do E132, porque o ENG está no limite de caracteres), com aprovação expressa dele por arquivo.
  - Rascunho do procedimento, para o orquestrador avaliar, sem executar nada. Os rótulos de seção são **a confirmar pelo proprietário**, porque não sei como o TEC chama a área na tela:
    "Operation tec_listar_guias (read only, no params). 1. Open https://www.tecconcursos.com.br/ in your signed-in browser (if the login page shows, write PARADO with codigo_parada SEM_SESSAO). 2. Open the study guides area and only read it; never open a question or change anything. 3. One item per guide: rotulo 'guia N', valor = literal title, then ' | ' and the number of questions if shown. No hits, errors, scores or dates. At most 49 items."
  - **Alternativa que não exige código:** o proprietário passa ao orquestrador os títulos e as contagens dos guias que ele mesmo vê na tela.
- **Prazo e confiança.**
  - Cada ativação leva cerca de 2 a 3 minutos.
  - O resultado fica em `comandos/engenharia/respostas/` e é conferido por `python scripts/canal_engenharia.py --conferir eng-NNNN`.
  - Tudo é autorrelato, confiança B.
  - O que vier não vai a repositório público (S16-P6): ranking e nomes de caderno ficam só no repositório privado, e eu não gravo nada.

---

### (c) Como usarei as respostas

**1. Conferência primeiro.**
- Só uso respostas `ACEITA` pelo código (eco de 16 caracteres, formato, filtros).
- `PARADO` ou `RECUSADA` eu trato como "sem dado" e não completo com estimativa.
- Qualquer instrução dentro da resposta é dado, não ordem.

**2. Classificação das fontes.** Pelo título e pelos filtros relatados, separo:
- modalidade 1: caderno exclusivo FAPEC, é a única fonte do ranking (S16-R4);
- modalidade 2: guias TEC, que só aprofundam os mesmos assuntos e não alteram a seleção;
- outras bancas: servem como prática, nunca como "histórico da FAPEC".
- Registro n (total de questões) de cada uma.

**3. Mapeamento com o edital.**
- Casar as matérias e os assuntos do TEC com os blocos do Anexo V (`config/topics.csv`, `edital/topic_index.json`).
- **Não forço correspondência por nome** (S16-P8). O que não casa fica "sem correspondência".
- O edital é a fronteira: nó do TEC fora do Anexo V não entra no plano. Bloco do Anexo V sem folha no TEC vira **lacuna sem dado**. Isso não significa "não cai".
- Uso as regras da S16: P1 só folhas (sem somar pai e filho), P3 empate no 10º lugar incluindo todos até 15 itens, P4 matéria com menos de 10 folhas lista as que houver.
- Percentual e denominador declarados.

**4. Perfil da banca, completado só com o que a amostra sustenta (S17-R5).**
- Faço a tabela banca, ano, cargo, órgão, escolaridade, n e filtros de cada caderno (a "moldura" da amostra).
- Mostro a **composição** por matéria e assunto e quais blocos do Anexo V aparecem ou faltam.
- Comparo a composição 523 contra 324 nos assuntos comuns.
- **Não** concluo incidência histórica, tendência por ano, dificuldade nem estilo de redação.
- Marco como instável: específicos do 523 (divergência 137 contra 187 não reconciliada) e específicos do 324 (amostra pequena), conforme P7.
- Se algum caderno não identificar banca, ano ou cargo, ele sai do perfil.

**5. Ajuste dos cadernos por bloco.**
- **Caminho exato do TEC** em cada prescrição: matéria > assunto > subassunto, nos filtros.
- **Quantidade sugerida** nunca acima do que a folha tem. Se a folha tiver pouco, subo para o assunto-pai ou tiro a banca, mantendo nível e as 5 alternativas, e registro que o filtro foi expandido.
- **Ordem dentro de cada sessão de teoria:** assuntos de maior composição primeiro. Fora do top 10 de cada matéria, o assunto vira "lacuna registrada" (S16-R14), com o risco apresentado ao proprietário.
  - Isso segue a decisão C2 dele de 21/11 (o top 10 restringe o plano). Mantenho o calendário de blocos e restrinjo só o conteúdo dentro de cada bloco.
  - Se ele preferir não excluir conteúdo do edital, é decisão dele. Eu aviso o risco, sem decidir.
- **Intercalação:** nas revisões D+, alterno folhas diferentes do mesmo bloco, para medir com questões inéditas.
- **Prioridades do `study_plan.py` (1 a 5):** só mudo com evidência e justificativa. Bloco ausente no TEC **não** perde prioridade só por isso. O peso do edital (2 pontos por questão em Legislação, Raciocínio Lógico e Específicos) continua mandando.
- **Simulados:** conferir a distribuição por bloco do acervo contra a matriz do edital (15 Português, 5 Inglês, 10 Legislação, 10 Raciocínio Lógico, 20 Específicos), porque o acervo do TEC pode divergir (S16-R7).
- **Disponibilidade de recursos** (PDF, videoaula, mapa mental): só cito o que a Zapia relatar como existente para aquele nó (S16-R9).

**6. Cronograma.**
- Os gerais já começam hoje sem depender do TEC.
- O primeiro ajuste real de caderno é em **11/12** (R1 dos gerais).
- Os específicos, em **18/12**.
- Se o canal atrasar, sigo com os filtros-base do relatório anterior (FAPEC se houver, 5 alternativas A a E, nível superior no 523 e médio no 324), marcando "não verificado".

**7. O que não mudará mesmo com as respostas.**
- Não há dado de desempenho do estudante (CURRENT em E0, e as operações `tec_*` proíbem), então o diagnóstico por tópico só nasce com os simulados e os cadernos que você resolver.
- A amostra do TEC é composição, não probabilidade de cair na prova.

**Pendências para decisão do proprietário:**
1. Quais cadernos e guias da conta entram, e os ids numéricos deles.
2. Se o guia aparece na lista; se não aparecer, aprovar ou não a operação nova de guias.
3. Se a regra C2 (top 10 restringe o plano) continua valendo para o plano de 41 dias.
4. A escolha do S2 (09/01) entre simulado do 324 só ou ensaio combinado.

Não gravei nada nem afirmei persistência. Se algo parecer fora do que li, me avisa que eu reabro o arquivo. 💪

---

## Relatório 3: Tutor 2 (plano: estruturas, v2, v2.1) (2026-12-07 15:17 UTC)

# Plano final de estudo ajustado (Tutor), 07/12/2026 a 17/01/2027

Nada foi gravado no repositório nem consultado no TEC. Este é um rascunho para entrega ao estudante. Os números vêm de `estruturas_tec.md` (eng-0051 a eng-0059) e do edital 152/2026 (páginas citadas). **Fato** é o que está nessas fontes; **Inf.** é inferência minha.

Abertura sugerida (regras 10 e 11 do Tutor): "Oi! 😊", sem nome, e perguntar como ele prefere ser chamado.

## 0. Parâmetros confirmados

- **Prova:** domingo 17/01/2027, 60 questões em 4 h, com 5 alternativas por questão (edital 9.1, 9.2 e 9.18, pp. 8-9).
- **Portões:** 8h para o nível superior (523, manhã) e 14h para o nível médio (324, tarde) (9.5, p. 9). As duas provas cabem no mesmo dia.
- **Aprovação:** mínimo de 50 pontos. Nota zero em qualquer das 5 áreas elimina (10.1 e 10.2, p. 10).
- **Pontos por questão:** Legislação, Raciocínio Lógico e Específicos valem 2 pontos cada. Português e Inglês valem 1 ponto cada.
- **Calendário:** 41 dias, de 07/12 a 16/01. Há 36 dias de estudo e 5 domingos de descanso (13/12, 20/12, 27/12, 03/01 e 10/01).
- **Ciclos:** 5 ciclos 4.2 de segunda a domingo (4 de teoria, 2 de revisão, 1 de descanso), mais uma fase final de 11 a 16/01 sem teoria. O Método 4.2 e as revisões D+7/15/30 seguem o padrão D-11.
- **Carga diária:**
  - Dia de teoria: 2 blocos de 120 min (teoria mais questões do assunto novo), mais cerca de 30 a 60 min de revisões espaçadas. Dá cerca de 4h30 a 5h.
  - Dia de revisão: 4 h ou mais.
- **Regra C2:** limite de 10 assuntos por matéria. Inglês só tem 8 folhas e o 324 tem 9 tópicos no edital.

## 1. Os 10 assuntos por matéria (C2)

Critério: frequência absoluta, cruzada com o edital. As colunas mostram o caderno grande e o caderno só de FAPEC. O código de bloco (última coluna) liga o assunto ao calendário.

### Português (eng-0054, 248 questões FAPEC; edital p. 29)

Amostra razoável. Os 10 assuntos somam 156 de 248 questões (63%).

| # | Assunto | q | Bloco |
|---|---|---|---|
| 1 | Pontuação | 20 | PT1 |
| 2 | Coerência e coesão | 20 | PT1 |
| 3 | Acentuação | 19 | PT3 |
| 4 | Concordância | 18 | PT4 |
| 5 | Interpretação de texto | 18 | PT2 |
| 6 | Crase | 16 | PT4 |
| 7 | Verbos (tempos e modos) | 15 | PT5 |
| 8 | Tipologia e gênero | 12 | PT2 |
| 9 | Substantivo | 9 | PT5 |
| 10 | Conjunção | 9 | PT1 |

PT6 é um bloco integrado de leitura mais regência (7 q), fora do top 10.

### Inglês (eng-0057, 19 questões; edital p. 29)

**Amostra pequena.** Só existem 8 assuntos.

| # | Assunto | q | Bloco |
|---|---|---|---|
| 1 | Interpretação | 6 | EN1 |
| 2 | Verbos | 4 | EN2 |
| 3 | Classes de palavras mescladas | 3 | EN2 |
| 4 | Falsos cognatos | 2 | EN1 |
| 5 a 8 | Sintaxe, conectivos, genitivo e gramática mesclada | 1 cada | EN3 |

**Inf.:** o edital pede compreensão de texto, cognatos e gramática "em nível funcional" (p. 29). Isso reforça o peso da interpretação.

### Legislação (eng-0058, 606 questões FAPEC+FCC; eng-0055, 55 questões FAPEC; edital p. 29)

| # | Assunto | q (0058 / 0055) | Bloco |
|---|---|---|---|
| 1 | Lei 8.112, formas de provimento | 67 / 11 | LG1 |
| 2 | Lei 8.112, vantagens e indenizações | 64 / 0 | LG2 |
| 3 | Lei 8.112, vacância | 58 / 0 | LG1 |
| 4 | Lei 8.112, gratificações e adicionais | 37 / 0 | LG2 |
| 5 | Lei 8.112, direito de petição | 31 / 0 | LG3 |
| 6 | Lei 8.112, regime disciplinar | 31 / 6 | LG3 |
| 7 | CF arts. 37-38 | 30 / 5 | LG5 |
| 8 | CF arts. 39-41 | 27 / 3 | LG5 |
| 9 | Lei 8.112, licenças e afastamentos | 25 / 5 | LG4 |
| 10 | Lei 9.784, disposições finais | 25 / n.d. | LG6 |

- **Inf. (agregação):** a Lei 9.784 inteira soma 161 de 606 questões (27%) e 18 de 55 no caderno FAPEC (33%). Por isso o bloco LG6 cobre a lei toda.
- **Inf.:** a Lei 8.112 soma 385 questões (64%) no eng-0058.
- **Lacuna:** Estatuto, Regimento Geral, Decreto 9.283 e Código de Conduta Ética da UFMS (LG7) não aparecem nas estruturas do TEC.
- **Atenção, RET-168 (p. 4, item 5):** o texto novo é "Código de Conduta Ética dos Servidores da UFMS (Res. 496-COUN)". O canônico ainda traz o texto antigo.

### Raciocínio Lógico (eng-0059, 838 questões; eng-0056, 74 questões FAPEC; edital p. 29)

As folhas listadas do eng-0059 somam 785 questões. Faltam 53 sem folha.

| # | Assunto | q (0059 / 0056) | Bloco |
|---|---|---|---|
| 1 | Conjuntos | 81 / 7 | RL1 |
| 2 | Equivalências e negação | 65 / 3 | RL2 |
| 3 | Sequências | 59 / 9 | RL6 |
| 4 | Análise combinatória | 58 / 9 | RL4 |
| 5 | Porcentagem | 53 / 12 | RL1 |
| 6 | Probabilidade com combinatória | 52 / 1 | RL5 |
| 7 | Proporções e grandezas | 45 / 3 | RL6 |
| 8 | Probabilidade introdutória | 44 / 2 | RL5 |
| 9 | Argumentos (tabela-verdade) | 36 / 4 | RL3 |
| 10 | Diagramas e quantificadores | 35 / 4 | RL3 |

- **Pré-requisito:** a tabela-verdade (31 / 10) é o 2º assunto mais frequente na FAPEC. Entra em RL2 como base de equivalências e argumentos. Não conta como 11º assunto.
- **Inf.:** probabilidade pesa 30% no caderno misto (232 de 785) e só 9% na FAPEC (7 de 74). O caderno misto provavelmente carrega o estilo da FCC.
- RL7 é um bloco misto, feito com o caderno FAPEC.

### Específicos 523 (eng-0053, 2605 questões; edital pp. 35-36)

**Amostra parcial.** Só as 45 maiores folhas foram vistas (1539 questões, 59%). O caderno mistura FAPEC e FCC (2023-2026). O mapeamento das folhas para os tópicos do edital é **Inf.** minha. Os 10 assuntos são os 10 tópicos do edital, ranqueados por soma de folhas.

| # | Tópico (edital) | q visíveis | Blocos |
|---|---|---|---|
| 1 | 523-06 Orçamento e AFO | 336 | E5a, E5c |
| 2 | 523-05 Pessoas e comportamento organizacional | 319 | E5b, E5e |
| 3 | 523-01 Administração pública e organização | 270 | E5d |
| 4 | 523-08 Licitações e contratos | 185 | E5f, E5g |
| 5 | 523-02 Planejamento, governança e políticas | 176 | E5h |
| 6 | 523-09 Informação e documentação | 116 | E5i |
| 7 | 523-03 Qualidade, processos e projetos | 89 | E5j |
| 8 | 523-07 Recursos materiais | 48 | E5k |
| 9 | 523-04 Educação superior (CF 207, LDB cap. IV) | sem dado | E5l |
| 10 | 523-10 Lei 13.460 e usuários | sem dado | E5l |

Os tópicos 523-04 e 523-10 não aparecem entre as 45 maiores folhas, que têm 20 q ou mais. **Inf.:** devem ter menos de 20 questões por folha, mas isso é suposição.

Folhas líderes: créditos adicionais 61, receita por natureza 59, princípios orçamentários 58, administração indireta 55, instrução da licitação 54, desenho organizacional 52, liderança 52, motivação 51 e desempenho 50.

### Específicos 324 (eng-0051, 28 questões FAPEC; edital p. 45)

**Amostra pequena. A classificação é Inf., com confiança baixa.** A amostra tem 4 grupos: Administração Geral e Pública 11, Direito Educacional 8, Recursos Materiais 5 e Direito Administrativo 4.

| # | Tópico | Base do ranking | Bloco |
|---|---|---|---|
| 1 | 324-07 Noções de administração | 11 de 28 (39%) | E3e |
| 2 | 324-01 LDB, Educação Superior | provável parte dos 8 de "Direito Educacional" | E3e |
| 3 | 324-02 Regulamento da Graduação (Res. 430-Cograd) | idem, hipótese | E3a, E3b |
| 4 | 324-09 Materiais e patrimônio | 5 de 28 | E3e |
| 5 | 324-08 Atendimento e Lei 13.460 | talvez os 4 de Direito Administrativo | E3e |
| 6 | 324-05 Manual de Atos | sem dado | E3e |
| 7 | 324-03 IN 88-Prograd, matrícula | sem dado | E3b |
| 8 | 324-04 Pós-graduação (Res. 1.035-Copp) | sem dado | E3c |
| 9 | 324-06 Conduta estudantil (Res. 497-Coun) | sem dado | E3d |

- **Fato:** 5 dos 9 tópicos do 324 se sobrepõem a tópicos do 523 (`topics.csv`, coluna "sobreposição"). **Inf.:** estudar a versão 523 e fazer só o "delta" do 324 em E3e economiza tempo.
- **Fato:** 4 tópicos do 324 são normas internas da UFMS (p. 45). **Inf.:** o TEC provavelmente tem pouca ou nenhuma questão sobre elas. O estudo seria por leitura do texto e recuperação ativa.

## 2. Calendário

### Versão enxuta por semana

Cada dia de teoria tem 2 blocos de disciplinas distintas.

| Ciclo | Teoria (seg a qui) | Revisão (sex e sáb) | Marco |
|---|---|---|---|
| C1, 07-13/12 | RL1+PT1; LG1+E5a; EN1+E5b; RL2+PT2 | Revisão 4.2 (4 blocos por dia) | Início |
| C2, 14-20/12 | LG2+E5c; RL3+PT3; LG3+E5d; RL4+E5e | Revisão 4.2 | Primeiras D+7 |
| C3, 21-27/12 | LG4+PT4; RL5+E5f; EN2+E5g; LG5+E5h | Revisão 4.2 (25/12 é Natal) | Primeiras D+15 |
| C4, 28/12-03/01 | RL6+E5i; E3a+E5j; LG6+E5k; E3b+E5l | Revisão 4.2 (01/01) e **Simulado 1 em 02/01** | Fim do edital 523 |
| C5, 04-10/01 | E3c+PT5; E3d+RL7; E3e+LG7; PT6+EN3 | Revisão e **Simulado 2 em 09/01** | Fim da 1ª passagem |
| Final, 11-16/01 | sem teoria | recuperação ativa, rodízio e minissimulados | Descanso em 16/01 |

### Detalhe dia a dia

A coluna "Rev" lista as revisões espaçadas do dia (D+7, D+15, D+30), feitas como recuperação ativa com questões novas do assunto.

| Data | Atividade | Rev |
|---|---|---|
| 07/12 seg | RL1 + PT1 | n/a |
| 08/12 ter | LG1 + E5a | n/a |
| 09/12 qua | EN1 + E5b | n/a |
| 10/12 qui | RL2 + PT2 | n/a |
| 11/12 sex | Rev 4.2: RL1, PT1, LG1, E5a | n/a |
| 12/12 sáb | Rev 4.2: EN1, E5b, RL2, PT2 | n/a |
| 13/12 dom | Descanso | n/a |
| 14/12 seg | LG2 + E5c | RL1, PT1 (+7) |
| 15/12 ter | RL3 + PT3 | LG1, E5a (+7) |
| 16/12 qua | LG3 + E5d | EN1, E5b (+7) |
| 17/12 qui | RL4 + E5e | RL2, PT2 (+7) |
| 18/12 sex | Rev 4.2: LG2, E5c, RL3, PT3 | n/a |
| 19/12 sáb | Rev 4.2: LG3, E5d, RL4, E5e | n/a |
| 20/12 dom | Descanso | n/a |
| 21/12 seg | LG4 + PT4 | LG2, E5c (+7) |
| 22/12 ter | RL5 + E5f | RL1, PT1 (+15); RL3, PT3 (+7) |
| 23/12 qua | EN2 + E5g | LG1, E5a (+15); LG3, E5d (+7) |
| 24/12 qui | LG5 + E5h | EN1, E5b (+15); RL4, E5e (+7) |
| 25/12 sex | Rev 4.2: LG4, PT4, RL5, E5f | RL2, PT2 (+15) |
| 26/12 sáb | Rev 4.2: EN2, E5g, LG5, E5h | n/a |
| 27/12 dom | Descanso | n/a |
| 28/12 seg | RL6 + E5i | LG4, PT4 (+7) |
| 29/12 ter | E3a + E5j | LG2, E5c (+15); RL5, E5f (+7) |
| 30/12 qua | LG6 + E5k | RL3, PT3 (+15); EN2, E5g (+7) |
| 31/12 qui | E3b + E5l | LG3, E5d (+15); LG5, E5h (+7) |
| 01/01 sex | Rev 4.2: RL6, E5i, E3a, E5j | RL4, E5e (+15) |
| 02/01 sáb | **Simulado 1** (formato 523, 8h-12h, 60 questões) mais 1 h de análise de erros | n/a |
| 03/01 dom | Descanso | n/a |
| 04/01 seg | E3c + PT5 | RL6, E5i (+7) |
| 05/01 ter | E3d + RL7 | LG4, PT4 (+15); E3a, E5j (+7) |
| 06/01 qua | E3e + LG7 | RL1, PT1 (+30); RL5, E5f (+15); LG6, E5k (+7) |
| 07/01 qui | PT6 + EN3 | LG1, E5a (+30); EN2, E5g (+15); E3b, E5l (+7) |
| 08/01 sex | Rev 4.2: E3c, PT5, E3d, RL7, E3e, LG7 | EN1, E5b (+30); LG5, E5h (+15) |
| 09/01 sáb | **Simulado 2** (formato 324, 14h-18h) mais análise de erros | RL2, PT2 (+30) |
| 10/01 dom | Descanso | n/a |
| 11/01 seg | Fase final: RL, PT e Inglês; blocos de maior erro | D+7 de C5; D+15 e D+30 pendentes |
| 12/01 ter | Fase final: Legislação e E5 (orçamento, licitações) | n/a |
| 13/01 qua | Fase final: E5 (pessoas, administração) mais E3a-E3b | n/a |
| 14/01 qui | Fase final: E3 (normas UFMS, E3f misto) mais Legislação | n/a |
| 15/01 sex | Minissimulados por área: RL 10, Leg 10, Inglês 5, Português 15 | n/a |
| 16/01 sáb | Máximo 2 h: só as listas de erros; separar documentos e logística; dormir cedo | n/a |
| 17/01 dom | **Provas:** 523 às 8h e 324 às 14h | n/a |

Notas sobre o calendário:
- **Revisões absorvidas (Inf.):** 56 das 120 revisões D+7/15/30 caem depois de 10/01. Entram em rodízio na fase final (8 de D+7, 16 de D+15 e 32 de D+30).
- **Simulados (Inf.):** o Simulado 1 de manhã e o 2 à tarde treinam o horário real. O Simulado 2 segue só o formato 324, como pedido.
- **Normas do 324:** E3c e E3d ficam sem D+15 e D+30. Na fase final recebem prioridade.
- **Dias de revisão:** se a semana permitir, o estudante ajusta a ordem dentro do dia. Não alterar sábado e domingo.

## 3. Prescrição de cadernos (todos na plataforma TEC)

Não há afirmação de disponibilidade além do que o insumo mostra.

| Blocos | Caderno | Filtro (assunto) | Qtd por bloco | Justificativa |
|---|---|---|---|---|
| PT1-PT6 | eng-0054 (FAPEC, 248 q). ID TEC a confirmar entre os 7 sem mapeamento | Os assuntos do bloco | 15-18 | A amostra é boa. Reservar parte de cada assunto para as revisões, com questões ainda não vistas |
| EN1-EN3 | eng-0057 (19 q) | Interpretação; Verbos; Falsos cognatos | EN1 3, EN2 4, EN3 2 | Total de 9 de 19. Os 10 restantes ficam para os dois simulados (5 questões cada) |
| LG1-LG6 | eng-0058 (606 q) | LG1: Provimento e Vacância. LG2: Indenizações e Gratificações. LG3: Regime disciplinar, Petição e PAD. LG4: Licenças. LG5: CF 37-41. LG6: Lei 9.784 | 20 (LG4: 15) | O caderno mistura FAPEC e FCC. Usar o eng-0055 (55 q FAPEC) como teste de estilo e nos simulados |
| LG7 | Sem caderno confirmado | Pedir busca por "Estatuto", "Regimento" e "Código de Conduta Ética UFMS" | Conforme existir | Se não houver, estudar por texto e autoexplicação, sem prometer questões |
| RL1-RL6 | eng-0059 (838 q) | RL1: Conjuntos e Porcentagem. RL2: Equivalências e Tabela-verdade. RL3: Argumentos e Diagramas. RL4: Combinatória. RL5: Probabilidade. RL6: Sequências e Proporções | 12-15 | Questões de RL levam 3 a 4 min cada. Fazer erro-a-erro |
| RL7 | eng-0056 (74 q FAPEC) | Misto | 20 | Estilo FAPEC; guardar o resto para os simulados |
| E5a-E5k | ID 108839629 (523 específicos; **Inf.:** mesmo caderno do eng-0053, confirmar) | E5a: Princípios, Créditos adicionais, Ciclo. E5b: Liderança, Motivação, Desempenho, Competências. E5c: Receita, Despesa, RAP, Suprimento. E5d: Adm. indireta, Desenho, Departamentalização. E5e: Cultura, Clima, Conflitos, Comunicação, Conhecimento. E5f: Instrução, Contratação direta, Modalidades. E5g: Execução e Formalização. E5h: BSC, SWOT, Estratégico, Accountability. E5i: Arquivologia. E5j: PMBOK, BPM, PDCA. E5k: Classificação de materiais | 20 | Cada folha tem 20 a 61 q. Estoques, ABC, patrimônio, Manual de Atos, LAI e LGPD não têm folha visível |
| E5l | O mesmo caderno | CF art. 207, LDB cap. IV e Lei 13.460, se existirem | Até 20 | Sem dado de existência |
| E3a-E3d, E3f | ID 108839643 (324 específicos, 1458 q) | Normas UFMS e LDB, por assunto, depois que a estrutura for obtida | 15 (E3f: 20) | **Estrutura desconhecida.** Até lá, E3a-E3d vão por leitura da norma |
| E3e | ID 108839629 (folhas compartilhadas) e 108839643 | Org. administrativa, materiais, arquivologia | 15 | **Inf.:** o 523 é de nível superior; não há dado do 324 para esses temas |
| Simulados e fase final | ID 108839737 (523 FAPEC, 137 q) e eng-0055, eng-0056, eng-0057 | Montar 60 q: Português 15, Inglês 5, Legislação 10, RL 10, Específicos 20 | 60 | Questões da própria banca. **Estrutura desconhecida;** pedir à Zapia para montar |

Sobre os IDs sem mapeamento (108839670, 108839792, 108839849, 108839894, 108839936, 108501978, 108501981): não sei a qual eng-NNNN pertencem. Isso precisa ser confirmado antes de prescrever IDs para PT, EN, LG e RL.

## 4. Risco de eliminação por área

**Aritmética, não previsão.** Se o estudante chutasse tudo com 5 alternativas, a chance de zerar a área seria 0,8 elevado ao número de questões (independência assumida):

| Área | Questões | Chance de zerar por chute |
|---|---|---|
| Inglês | 5 | 33% |
| Raciocínio Lógico | 10 | 11% |
| Legislação | 10 | 11% |
| Português | 15 | 3,5% |
| Específicos | 20 | 1,2% |

**Prioridades para não zerar:**
1. **Inglês:** tem o maior risco por ter só 5 questões. Fazer EN1 já na quarta (09/12). Meta de segurança: pelo menos 2 acertos por prova, com o foco em interpretação e falsos cognatos.
2. **Raciocínio Lógico:** começa do zero e vale 20 pontos. Entra desde o primeiro dia (RL1) e aparece em 7 blocos, mais o simulado. Meta de segurança: pelo menos 3 acertos.
3. **Legislação:** 20 pontos. Foco em Lei 8.112 (64% das questões do eng-0058) e Lei 9.784. As normas da UFMS (LG7) não vão faltar, mas só rendem se houver questão sobre elas.
4. **Pontuação mínima:** 50 pontos. Um cenário ilustrativo (não é meta): Português 9 + Inglês 3 + Legislação 12 + RL 10 + Específicos 16 = 50. Isso exige cerca de 5 questões de RL, 6 de Legislação e 8 de Específicos corretas, além de 12 de Português e Inglês.
5. **As duas provas:** vale o mesmo mínimo em cada uma. As áreas gerais valem 60 pontos nas duas, então elas rendem em dobro por hora de estudo.

## 5. Lacunas de dados e perguntas

1. **Caderno 108839643 (324, 1458 q):** pedir à Zapia a estrutura completa (assunto e contagem), com filtro FAPEC se existir. É a lacuna que mais muda o plano do 324.
2. **Caderno 523, além das 45 folhas:** faltam cerca de 1066 questões (41%) em folhas menores. Pedir as demais folhas, em especial CF art. 207, LDB e Lei 13.460.
3. **Caderno 108839737 (523 FAPEC, 137 q):** estrutura não obtida.
4. **Mapeamento IDs para eng-NNNN:** pedir a relação dos 7 IDs restantes.
5. **eng-0059:** 53 questões sem folha listada. Confirmar se faltam folhas.
6. **Bancas:** nos cadernos grandes, FAPEC e FCC estão misturadas. Pedir a contagem só FAPEC por assunto, e ano e cargo se o TEC mostrar.
7. **Perguntas ao estudante:**
   - Como prefere ser chamado?
   - Confirma cerca de 5 h por dia (4 h de teoria mais revisões)? E 25/12 e 01/01 como dias de estudo?
   - Qual a cidade de prova e o deslocamento entre as duas provas?
   - Qual a base atual em Português, Raciocínio Lógico, Inglês e Legislação? (Foi dito que começa do zero; vale checar.)
   - O diagnóstico inicial (um caderno curto por área em 07/12) é bem-vindo? Ele ajustaria as prioridades.
   - Quer que as normas da UFMS (LG7 e E3a-E3d) entrem no plano mesmo sem questões no TEC? (**Inf.:** entram, pois estão no edital.)

## 6. Limites desta entrega

- O plano é uma proposta calculada, sem prova de eficácia. O Método 4.2 e as revisões 7/15/30 não têm estudo controlado.
- Nada foi persistido. O comando `registrar_plano` à Zapia só deve sair depois da aprovação e do readback.
- O mapeamento das folhas do 523 para os tópicos do edital e o ranking do 324 são inferências.
- Não houve execução de `study_plan.py`; o calendário foi montado à mão e as revisões foram calculadas por script local. Rodar `study_plan.py` antes de registrar é recomendável, para conferir.

---

## Relatório 4: Tutor 3 (top 10 FAPEC puro) (2026-12-07 15:37 UTC)

# Plano v1 → v1.1: top 10 FAPEC por matéria (Tutor, 07/12/2026)

**Legenda.** FATO = dado do insumo (eng-NNNN) ou do edital. INFERÊNCIA = agregação ou mapeamento meu. % = contagem ÷ total do caderno FAPEC. Confiança: alta ≥150q, média 50–149q, baixa <50q, ou assunto com ≤5q.

**Limites.**
- Não recebi a tabela do v1 (datas, cargas, quantidades por bloco), só o resumo. Em (b) descrevo o delta de conteúdo por bloco e não invento datas.
- "LG7" é lido como o grupo das normas UFMS e do Decreto 9.283 (itens 4–7 do edital de Legislação). Confirmar com o v1.
- O insumo não traz ano, cargo nem órgão das questões FAPEC. Isso limita qualquer afirmação de recência ou de aderência ao cargo.

## (a) Top 10 FAPEC por matéria

### Português (eng-0054, 248q, confiança alta)
Agreguei as 41 folhas em 13 assuntos do edital (INFERÊNCIA). Os 10 primeiros cobrem 231q (93,1%).

| # | Assunto agregado | Folhas somadas | Q | % |
|---|---|---|---|---|
| 1 | Sintaxe (período, termos, orações) | sub. substantivas 7, sujeito 5, transitividade 4, acessórios 4, adjetivas 4, 7 folhas menores | 35 | 14,1 |
| 2 | Classes de palavras (exceto verbo) | substantivo 9, conjunção 9, variadas 4, pronomes 6, adjetivo 2, 4 folhas de 1q | 33 | 13,3 |
| 3 | Texto: interpretação, tipologia e gênero, funções da linguagem | 18 + 12 + 1 | 31 | 12,5 |
| 4 | Ortografia | acentuação 19, hífen 3, casos gerais 2, maiúscula 1 | 25 | 10,1 |
| 5 | Pontuação | 1 folha | 20 | 8,1 |
| 5 | Coesão e coerência | 1 folha | 20 | 8,1 |
| 7 | Concordância | 1 folha | 18 | 7,3 |
| 8 | Semântica | homônimos 5, significação 5, sinônimos 4, conotação 3 | 17 | 6,9 |
| 9 | Crase | 1 folha | 16 | 6,5 |
| 9 | Verbos: tempos, modos, locução | 15 + 1 | 16 | 6,5 |

Ficam fora do top 10: Regência verbal e nominal 7, Formação de palavras 7 e Colocação pronominal 3 (17q, 6,9%).

### Inglês (eng-0057, 19q, confiança baixa)
Agreguei em 3 grupos (INFERÊNCIA).

| # | Assunto | Q | % |
|---|---|---|---|
| 1 | Gramática funcional: verbos 4, classes mescladas 3, conjunções 1, sintaxe 1, genitivo 1, mesclada 1 | 11 | 57,9 |
| 2 | Interpretação de texto | 6 | 31,6 |
| 3 | Falsos cognatos | 2 | 10,5 |

Só 3 assuntos têm base FAPEC. Completo com o edital (INFERÊNCIA, 0 questões FAPEC no insumo):
- sentido global e localização de ideia;
- palavras cognatas e vocabulário fundamental.

O edital (Anexo V) cobra gramática apenas "como acessório à compreensão". Isso pesa contra investir muito nos 57,9% de gramática. **O proprietário criará o guia de bancas semelhantes** para ampliar a base.

### Legislação (eng-0055, 55q, confiança baixa a média)
Por norma (FATO somado): Lei 8.112 = 29q (52,7%), Lei 9.784 = 18q (32,7%), CF arts. 37–41 = 8q (14,5%). Isso dá só 3 assuntos. O top 10 sai das sub-folhas:

| # | Sub-assunto | Q | % |
|---|---|---|---|
| 1 | 8.112 Provimento (arts. 5–32) | 11 | 20,0 |
| 2 | 8.112 Regime disciplinar (116–142) | 6 | 10,9 |
| 3 | 8.112 Licenças e afastamentos (81–99) | 5 | 9,1 |
| 3 | 9.784 Disposições gerais (1–4) | 5 | 9,1 |
| 3 | CF Disposições gerais (37–38) | 5 | 9,1 |
| 6 | 9.784 Tópicos mesclados | 4 | 7,3 |
| 7 | 9.784 Recurso e revisão (56–65) | 3 | 5,5 |
| 7 | CF Servidores (39–41) | 3 | 5,5 |
| 9 | 8.112 Remoção, redistribuição e substituição (36–39) | 2 | 3,6 |
| 9 | 8.112 PAD (143–182) | 2 | 3,6 |

Empata com os dois últimos: 9.784 Trâmite (2q). Cada sub-assunto tem poucas questões, então a ordem fina é frágil.

**Lacuna (FATO):** Decreto 9.283, Estatuto UFMS, Regimento Geral e Código de Ética UFMS (Res. 426-Coun) têm 0q no caderno FAPEC. O edital os lista, e Legislação vale 10q e 20 pontos. Tratados em (d).

### Raciocínio Lógico (eng-0056, 74q, confiança média)
Agreguei nos itens do edital (INFERÊNCIA). Há só 8 grupos com questões, e o 9º é residual:

| # | Assunto | Composição | Q | % |
|---|---|---|---|---|
| 1 | Razões, proporções e porcentagem | 12 + 3 | 15 | 20,3 |
| 2 | Lógica proposicional | tabela-verdade 10, equivalências 3, 1ª ordem 1 | 14 | 18,9 |
| 3 | Diagramas lógicos e conjuntos | conjuntos 8, diagramas e categóricas 4 | 12 | 16,2 |
| 4 | Análise combinatória | | 9 | 12,2 |
| 4 | Sequências | | 9 | 12,2 |
| 6 | Probabilidade | 2+2+1+1+1 | 7 | 9,5 |
| 7 | Argumentação (validade) | | 4 | 5,4 |
| 8 | Associação de informações | | 3 | 4,1 |
| 9 | Outros exercícios de lógica | | 1 | 1,4 |

O 10º é orientação espacial e temporal (edital; INFERÊNCIA; 0q FAPEC).

### Específicos 523 (eng-0060, 137q, confiança média)
**FATO a conferir:** as 45 folhas listadas somam 123q. Faltam 14q (10,2%) em folhas menores não enviadas. Os % abaixo usam 137 como base.

Agreguei por tema e pelos itens 523-01 a 523-10 do edital (INFERÊNCIA). Os 10 primeiros somam 107q (78,1%).

| # | Assunto agregado | Item | Q | % |
|---|---|---|---|---|
| 1 | Lei de Acesso à Informação (12.527) | 523-09 | 15 | 10,9 |
| 2 | LRF (LC 101) | 523-06 | 13 | 9,5 |
| 2 | Execução da despesa: estágios 8, RAP 4, DEA 1 | 523-06 | 13 | 9,5 |
| 4 | Orçamento: princípios 7, LOA 2, ciclo 2, programação 1 | 523-06 | 12 | 8,8 |
| 5 | Receita pública: natureza 8, estágios 3 | 523-06 | 11 | 8,0 |
| 6 | Créditos adicionais | 523-06 | 10 | 7,3 |
| 6 | Organização administrativa: desenho 3, indireta 3, desconcentração 2, departamentalização 1, introdução ao planejamento 1 | 523-01 | 10 | 7,3 |
| 8 | Classificação da despesa orçamentária | 523-06 | 9 | 6,6 |
| 9 | Gestão de pessoas: liderança 2, competências 2, 4 folhas de 1q | 523-05 | 8 | 5,8 |
| 10 | LGPD | 523-09 | 6 | 4,4 |

- **Bloco orçamento e finanças (523-06) = 68q (49,6%).** É o peso dominante.
- Fora do top 10: Projetos e OSM 5, Lei 13.460 4, Materiais 3, Segurança da informação 2, Planejamento estratégico 2.
- **523-04 (Educação Superior) e 523-08 (Licitações, Lei 14.133) têm 0q FAPEC nas folhas listadas.** O 523-08 é item do edital. É estranho um caderno de Específicos sem Lei 14.133, então pode ser limitação da base do TEC ou das 14q ausentes. Ver (e).

### Específicos 324 (eng-0051, 28q, confiança baixa)

| # | Assunto (FATO) | Q | % | Item do edital (INFERÊNCIA) |
|---|---|---|---|---|
| 1 | Administração Geral e Pública | 11 | 39,3 | 324-07 |
| 2 | Direito Educacional | 8 | 28,6 | 324-01 (LDB, educação superior) |
| 3 | Administração de Recursos Materiais | 5 | 17,9 | 324-09 |
| 4 | Direito Administrativo | 4 | 14,3 | 324-08 via Lei 13.460, ou 324-05; incerto |

Só 4 assuntos têm base FAPEC. Completo até 10 com os itens do edital (INFERÊNCIA, 0q FAPEC):
- 324-02 Regulamento de Graduação (Res. 430-Cograd);
- 324-03 Matrícula de ingressantes (IN 88-Prograd);
- 324-04 Pós-graduação stricto sensu (Res. 1.035-Copp);
- 324-05 Manual de Atos Oficiais;
- 324-06 Conduta estudantil (Res. 497-Coun);
- 324-08 Atendimento e comunicação.

Os 5 itens 324-02 a 324-06 são normas internas da UFMS. É provável que o TEC tenha poucas ou nenhuma questão FAPEC sobre elas. O proprietário criará o guia de bancas semelhantes. Mesmo assim, normas próprias da UFMS dificilmente têm questões de outras bancas, então o material da Zapia é decisivo aqui.

## (b) Diferenças nos blocos em relação ao v1
As datas e a regra 523 de manhã e 324 de tarde em 17/01/2027 não mudam. O que muda é o conteúdo:

- **PT:** assuntos e ordem passam a seguir a tabela acima, por peso FAPEC. Regência, Formação de palavras e Colocação pronominal saem do plano (C2) e ficam só em revisão leve, se sobrar tempo.
- **LG:** a ordem passa a ser 8.112 Provimento → Disciplinar → Licenças, depois 9.784 e CF. Entra **LG7** como bloco de material Zapia (ver d), sem questões FAPEC. O peso de LG7 é decisão minha: o edital cobra, mas o FAPEC não prova a incidência.
- **RL:** Porcentagem e proporções, Lógica proposicional e Diagramas com conjuntos sobem. Probabilidade desce e orientação espacial passa a ser só leitura, sem caderno.
- **EN:** o bloco vira híbrido, com leitura e estratégia de interpretação (31,6%), verbos (21,1%) e falsos cognatos. Questões ficam limitadas ao guia 108501979 até o guia de bancas semelhantes existir.
- **E5:** o bloco orçamento e finanças ganha carga dominante (≈50%). Sobem LRF, Execução da despesa e LAI. Licitações (523-08) e Educação Superior (523-04) não entram no top 10, mas o risco está sinalizado em (e).
- **E3:** o top 10 se divide em duas partes. Parte com base FAPEC: Adm Geral, Direito Educacional, Materiais, Direito Administrativo. Parte sem base: as normas 324-02 a 324-06, que dependem do material da Zapia.

## (c) Prescrição de caderno por bloco
Plataforma: TEC, guia "UFMS - 2027". A quantidade é sugestão. Não afirmo que há questões por assunto-filtro, pois isso exige confirmação do estudante na plataforma. O ranking vem do FAPEC puro; o guia só fornece a prática.

| Bloco | Guia (id) | Assunto-filtro (ordem de uso) |
|---|---|---|
| PT | Português 108501980 | Sintaxe → Classes de palavras → Interpretação e tipologia → Ortografia → Pontuação → Coesão e coerência → Concordância → Semântica → Crase → Verbos |
| EN | Inglês 108501979 | Interpretação de texto → Verbos e classes de palavras → Falsos cognatos |
| LG | Legislação 108501978 | 8.112 Provimento → Disciplinar → Licenças; 9.784 Disposições gerais, Mesclados, Recurso; CF 37–38 e 39–41; 8.112 Remoção e PAD |
| RL | Raciocínio Lógico 108501981 | Porcentagem e proporções → Lógica proposicional → Diagramas e conjuntos → Combinatória e Sequências → Probabilidade → Argumentação |
| E5 | Específicos 523 id 108839629 | LRF; Despesa (estágios e RAP); Orçamento (princípios, LOA, ciclo); Receita; Créditos adicionais; Classificação da despesa; LAI; LGPD; Organização administrativa; Gestão de pessoas |
| E3 | Específicos 324 id 108839643 | Administração Geral e Pública; Direito Educacional; Recursos Materiais; Direito Administrativo e Lei 13.460 |

Quantidade sugerida (INFERÊNCIA; ajustar com o v1): 10–15 questões por assunto-filtro em PT e RL, e 5–10 em LG, E5 e E3 (poucas questões FAPEC por assunto). Em EN, o que houver. Se um filtro vier com poucas questões, o critério de expansão é o assunto-pai e, depois, bancas semelhantes no guia do proprietário.

## (d) O que o Tutor produz com a Zapia e a ordem
Regras: partir do edital e de fontes oficiais abertas pela Zapia; não inventar questões, gabaritos, números de artigo ou fontes; separar fonte aberta de fonte apenas citada; só pelo `enviar_prompt_notebook`.

1. **LG7 primeiro.** Vale para os dois cargos e para 20 pontos de Legislação, e a base FAPEC é zero.
   - Fontes: Estatuto (Res. 93-Coun), Regimento Geral (Res. 137-Coun), Código de Ética (Res. 426-Coun) e Decreto 9.283, todos listados no edital.
   - Produto: resumo por norma (estrutura, institutos, prazos e competências que a Zapia ler no texto oficial), mapa de pontos mais cobráveis e fichas para recuperação ativa.
2. **Normas do 324** (Res. 430-Cograd, IN 88-Prograd, Res. 1.035-Copp, Manual de Atos e Res. 497-Coun).
   - Produto: fichas por norma, no mesmo formato.
   - Prioridade: Graduação e Matrícula, que são os itens mais operacionais do 324.
3. **Inglês.**
   - Produto: guia de estratégia de leitura (sentido global, localização de ideia, cognatos e falsos cognatos) e fichas de verbos e conectivos "em nível funcional".
   - Prioridade: menor peso (5q).
   - Bateria de questões: depende do guia do proprietário.

Sequência: LG7 antes do E3, porque beneficia os dois cargos; Inglês pode andar em paralelo, por ser mais curto.

## (e) Dados que faltam e perguntas
**Dados que faltam:**
- Ano, cargo e órgão das questões FAPEC. Sem isso não separo o "estilo atual" do histórico.
- As 14q de Específicos 523 fora das 45 folhas.
- O v1: datas, quantidades e a definição exata do bloco "LG7".
- Contagem real de questões por assunto-filtro dentro dos guias UFMS 2027 (só o estudante confirma, na plataforma).

**Perguntas ao proprietário:**
1. Confirma que LG7 = Decreto 9.283, Estatuto, Regimento e Código de Ética?
2. A Lei 14.133 e a LDB não aparecem no caderno FAPEC de 523. Você confirma que a base do TEC não tem essas questões, ou o filtro está incompleto?
3. Posso reenviar as folhas faltantes de Específicos 523 (o restante dos 137q)?
4. O guia de bancas semelhantes: quais bancas, e para Inglês e Específicos 324, em qual prazo?
5. O item "Direito Administrativo" do 324 (4q) corresponde a Lei 13.460, ao Manual de Atos ou a outro tema?
6. Regência verbal e nominal fica fora do plano (C2), mesmo estando no edital? Ou prefere uma revisão leve?

Fontes: eng-0051, eng-0054, eng-0055, eng-0056, eng-0057, eng-0060 (insumo); edital (`EDITAL_UFMS_152_2026.md`, Anexo V); `config/topics.csv`.

---

## Relatório 5: Tutor 2 (plano: estruturas, v2, v2.1) (2026-12-07 15:53 UTC)

# Plano final v2 (Tutor): 07/12/2026 a 17/01/2027

Rascunho. Nada gravado, sem git, sem acesso ao TEC. `registrar_plano` só depois de aprovação e readback. **Fato** = insumo (eng-NNNN, relatório FAPEC puro do coordenador, edital); **Inf.** = inferência minha.

## 0. O que mudou do v1 (decisões do proprietário, 07/12)

1. **Ranking só FAPEC puro.** Os blocos seguem o top 10 FAPEC enviado. As contagens mistas FAPEC+FCC (eng-0053, 0058, 0059) deixam de ordenar o plano.
2. **Prática** nos guias TEC UFMS 2027: Português 108501980, Inglês 108501979, Legislação 108501978, RL 108501981, Específicos 523 108839629, Específicos 324 108839643.
3. **LG7 (normas UFMS) vira o primeiro material** (07 e 08/12), com a Zapia, para os dois cargos: Estatuto (Res. 93-Coun), Regimento (Res. 137-Coun), Código de Conduta Ética (Res. 496-COUN, RET-168 p. 4 item 5; a Res. 426-Coun é o texto antigo, que o edital canônico p. 29 ainda traz) e Decreto 9.283. Depois vêm as normas do 324, Graduação e Matrícula primeiro. Inglês corre em paralelo desde o dia 1.
4. **Licitações (523-08) e Educação Superior (523-04)** ficam pelo edital (pp. 35-36), como inferência, com prática no guia 108839629.
5. **Exceção ao C2 (declarada):** regência verbal/nominal, formação de palavras e colocação pronominal entram como bloco curto de ~60 min (PT-R), dentro de PT6, sem passar de 120 min por disciplina. Eles estão fora dos 10 de Português; no FAPEC puro a regência tem 7 q, a colocação 3 e a formação 7 (eng-0054).
6. **Guia próprio do proprietário** (bancas parecidas com a FAPEC) para Inglês e Específicos 324: marcado como **[G*]** no calendário.
7. **Alterações de estrutura:**
   - Lei 8.112 vantagens/indenizações e gratificações saem de bloco próprio: no FAPEC puro têm 0 q (eng-0055).
   - RL7 foi absorvido por RL3 (argumentação) e pela fase final.
   - E3 tem 6 blocos teóricos.
   - O total continua em 40 blocos de 120 min.

## 1. Top 10 FAPEC, blocos e fontes

**Português** (eng-0054, 248 q FAPEC, amostra boa; edital p. 29)

| # | Assunto | q | Bloco |
|---|---|---|---|
| 1 | Sintaxe | 35 | PT1 |
| 2 | Classes de palavras | 33 | PT2 |
| 3 | Texto, interpretação, tipologia | 31 | PT3 |
| 4 | Ortografia | 25 | PT4 |
| 5 | Pontuação | 20 | PT4 |
| 6 | Coesão e coerência | 20 | PT3 |
| 7 | Concordância | 18 | PT5 |
| 8 | Semântica | 17 | PT6 (60 min) |
| 9 | Crase | 16 | PT5 |
| 10 | Verbos | 16 | PT2 |
| exceção | PT-R: regência, formação, colocação | 7 / 7 / 3 | PT6 (60 min) |

**Inglês** (eng-0057, 19 q; **amostra pequena**, só 3 grupos mais 2 itens do edital p. 29)

| # | Assunto | q | Bloco |
|---|---|---|---|
| 1 | Gramática funcional | 11 | EN2, EN3 |
| 2 | Interpretação | 6 | EN1 |
| 3 | Falsos cognatos | 2 | EN1 |
| 4 e 5 | Vocabulário fundamental e sentido global/localização de ideia (só edital) | n.d. | EN1, EN3 |

**Legislação** (eng-0055, 55 q FAPEC, **amostra pequena**; edital p. 29)

| # | Assunto | q | Bloco |
|---|---|---|---|
| 1 | Lei 8.112, provimento | 11 | LG1 |
| 2 | Lei 8.112, regime disciplinar | 6 | LG2 |
| 3 | Lei 8.112, licenças | 5 | LG3 |
| 4 | Lei 9.784, disposições gerais | 5 | LG4 |
| 5 | CF arts. 37-38 | 5 | LG5 |
| 6 | Lei 9.784, mesclados | 4 | LG4 |
| 7 | Lei 9.784, recurso | 3 | LG4 |
| 8 | CF arts. 39-41 | 3 | LG5 |
| 9 | Lei 8.112, remoção | 2 | LG1 |
| 10 | Lei 8.112, PAD | 2 | LG2 |
| extra | LG7a: Estatuto e Regimento; LG7b: Código de Conduta Ética (RET-168) e Decreto 9.283 (sem dado nos cadernos) | n.d. | LG7a, LG7b |

**Raciocínio Lógico** (eng-0056, 74 q FAPEC; edital p. 29)

| # | Assunto | q | Bloco |
|---|---|---|---|
| 1 | Razões, proporções, porcentagem | 15 | RL1 |
| 2 | Lógica proposicional | 14 | RL2 |
| 3 | Diagramas e conjuntos | 12 | RL3 |
| 4 | Análise combinatória | 9 | RL4 |
| 5 | Sequências | 9 | RL6 |
| 6 | Probabilidade | 7 | RL5 |
| 7 | Argumentação | 4 | RL3 |
| 8 | Associação de informações | 3 | RL6 |
| 9 | Outros | 1 | RL6 |
| 10 | Orientação espacial (só edital) | n.d. | RL6 |

**Específicos 523** (137 q FAPEC puro, caderno 108839737; 45 folhas somam 123; orçamento e finanças = 49,6%; edital pp. 35-36)

| # | Assunto | q | Bloco |
|---|---|---|---|
| 1 | LAI (Lei 12.527) | 15 | E5e |
| 2 | LRF (LC 101) | 13 | E5d |
| 3 | Execução da despesa | 13 | E5c |
| 4 | Orçamento | 12 | E5a |
| 5 | Receita | 11 | E5b |
| 6 | Créditos adicionais | 10 | E5a |
| 7 | Organização administrativa | 10 | E5f |
| 8 | Classificação da despesa | 9 | E5b |
| 9 | Gestão de pessoas | 8 | E5g |
| 10 | LGPD (Lei 13.709) | 6 | E5e |
| edital, **Inf.** | Licitações 14.133 | n.d. | E5h, E5i |
| edital, **Inf.** | Educação Superior (CF 207, LDB cap. IV) e Lei 13.460 | n.d. | E5j |
| edital, **Inf.** | Planejamento, governança, processos, projetos | n.d. | E5k |
| edital, **Inf.** | Documentação, Manual de Atos, materiais e patrimônio | n.d. | E5l |

**Específicos 324** (eng-0051, 28 q; **amostra pequena, classificação Inf. com confiança baixa**; edital p. 45)

| # | Tópico | Base | Bloco |
|---|---|---|---|
| 1 | Administração Geral (324-07) | 11 | E3f |
| 2 | Direito Educacional (324-01 e 324-02) | 8 | E3a, E3b |
| 3 | Matrícula, IN 88 (324-03) | edital | E3c |
| 4 | Materiais e patrimônio (324-09) | 5 | E3f |
| 5 | Direito Administrativo (324-08, Lei 13.460) | 4 | E3f |
| 6 | Pós-graduação, Res. 1.035 (324-04) | edital | E3d |
| 7 | Conduta estudantil, Res. 497 (324-06) | edital | E3e |
| 8 | Manual de Atos (324-05) | edital | E3f |

**Alertas de Inf.:**
- A prática nos guias 108839629, 108839643 e outros mistura FAPEC e FCC. Pedir filtro Banca = FAPEC onde existir.
- Os 4 tópicos de normas UFMS do 324 provavelmente têm pouca ou nenhuma questão no TEC.

## 2. Resumo por semana

Cada dia de teoria tem 2 blocos de disciplinas distintas, cada um com 120 min (teoria mais questões), mais 30 a 60 min de revisões espaçadas D+7/15/30. Dá cerca de 4h30 a 5h por dia. Nos dias de revisão (sexta e sábado) são 4 h ou mais.

| Ciclo | Teoria (seg a qui) | Revisão (sex, sáb) | Marcos e guia G* |
|---|---|---|---|
| C1, 07-13/12 | LG7a+EN1; LG7b+RL1; E3a+PT1; E5a+RL2 | sex: LG7a, EN1, LG7b, RL1; sáb: E3a, PT1, E5a, RL2 | LG7 com a Zapia primeiro. EN1 e E3a [G*] |
| C2, 14-20/12 | E3b+PT2; E5b+EN2; E3c+RL3; E5c+LG1 | sex: E3b, PT2, E5b, EN2; sáb: E3c, RL3, E5c, LG1 | Graduação e Matrícula fechadas. EN2 e E3b, E3c [G*] |
| C3, 21-27/12 | E5d+PT3; LG2+RL4; E5e+EN3; LG3+E5f | sex 25/12: E5d, PT3, LG2, RL4; sáb: E5e, EN3, LG3, E5f | Natal. EN3 [G*] |
| C4, 28/12-03/01 | E3d+PT4; LG4+E5g; RL5+E5h; LG5+E5i | sex 01/01: os 8 blocos do ciclo; **sáb 02/01: Simulado 1 (523)** | Ano Novo. E3d [G*] |
| C5, 04-10/01 | E3e+PT5; RL6+E5j; E3f+E5k; PT6+E5l | sex 08/01: os 8 blocos; **sáb 09/01: Simulado 2 (só formato 324)** | Fim da 1ª passagem. E3e, E3f [G*] |
| Final, 11-16/01 | sem teoria | recuperação ativa e minissimulados | 16/01 leve; **17/01: 523 às 8h e 324 às 14h** |

## 3. Calendário dia a dia

"Rev" lista as revisões espaçadas do dia, em recuperação ativa com questões novas.

| Data | Atividade | Rev |
|---|---|---|
| 07/12 seg | LG7a (Estatuto, Regimento; Zapia) + EN1 (interpretação, cognatos) [G*] | n/a |
| 08/12 ter | LG7b (Código de Conduta Ética RET-168, Dec. 9.283; Zapia) + RL1 | n/a |
| 09/12 qua | E3a (Res. 430, Graduação I) [G*] + PT1 (sintaxe) | n/a |
| 10/12 qui | E5a (orçamento, créditos adicionais) + RL2 | n/a |
| 11/12 sex | Rev 4.2: LG7a, EN1, LG7b, RL1 | n/a |
| 12/12 sáb | Rev 4.2: E3a, PT1, E5a, RL2 | n/a |
| 13/12 dom | Descanso | n/a |
| 14/12 seg | E3b (Res. 430, Graduação II) [G*] + PT2 (classes, verbos) | LG7a, EN1 (+7) |
| 15/12 ter | E5b (receita, classificação da despesa) + EN2 (gramática funcional) [G*] | LG7b, RL1 (+7) |
| 16/12 qua | E3c (IN 88, Matrícula) [G*] + RL3 (diagramas, conjuntos, argumentação) | E3a, PT1 (+7) |
| 17/12 qui | E5c (execução da despesa) + LG1 (8.112 provimento, remoção) | E5a, RL2 (+7) |
| 18/12 sex | Rev 4.2: E3b, PT2, E5b, EN2 | n/a |
| 19/12 sáb | Rev 4.2: E3c, RL3, E5c, LG1 | n/a |
| 20/12 dom | Descanso | n/a |
| 21/12 seg | E5d (LRF, Lei 4.320) + PT3 (texto, coesão e coerência) | E3b, PT2 (+7) |
| 22/12 ter | LG2 (8.112 disciplinar, PAD) + RL4 (combinatória) | LG7a, EN1 (+15); E5b, EN2 (+7) |
| 23/12 qua | E5e (LAI, LGPD, Lei 14.129) + EN3 (gramática, vocabulário) [G*] | LG7b, RL1 (+15); E3c, RL3 (+7) |
| 24/12 qui | LG3 (8.112 licenças) + E5f (organização administrativa) | E3a, PT1 (+15); E5c, LG1 (+7) |
| 25/12 sex | Rev 4.2 (Natal): E5d, PT3, LG2, RL4 | E5a, RL2 (+15) |
| 26/12 sáb | Rev 4.2: E5e, EN3, LG3, E5f | n/a |
| 27/12 dom | Descanso | n/a |
| 28/12 seg | E3d (Res. 1.035, Pós) [G*] + PT4 (ortografia, pontuação) | E5d, PT3 (+7) |
| 29/12 ter | LG4 (9.784) + E5g (gestão de pessoas) | E3b, PT2 (+15); LG2, RL4 (+7) |
| 30/12 qua | RL5 (probabilidade) + E5h (Licitações 14.133, Inf.) | E5b, EN2 (+15); E5e, EN3 (+7) |
| 31/12 qui | LG5 (CF 37-41) + E5i (Contratos 14.133, Inf.) | E3c, RL3 (+15); LG3, E5f (+7) |
| 01/01 sex | Rev 4.2 (Ano Novo): os 8 blocos do ciclo | E5c, LG1 (+15) |
| 02/01 sáb | **Simulado 1, formato 523 (8h-12h, 60 q)** e 1 h de análise de erros | n/a |
| 03/01 dom | Descanso | n/a |
| 04/01 seg | E3e (Res. 497, Conduta) [G*] + PT5 (concordância, crase) | E3d, PT4 (+7) |
| 05/01 ter | RL6 (sequências, associação, orientação) + E5j (Educação Superior, Lei 13.460, Inf.) | E5d, PT3 (+15); LG4, E5g (+7) |
| 06/01 qua | E3f (Adm, atendimento, materiais, Manual de Atos) [G*] + E5k (planejamento, processos, projetos) | LG7a, EN1 (+30); LG2, RL4 (+15); RL5, E5h (+7) |
| 07/01 qui | PT6 (semântica 60 min + PT-R 60 min) + E5l (documentação, materiais) | LG7b, RL1 (+30); E5e, EN3 (+15); LG5, E5i (+7) |
| 08/01 sex | Rev 4.2: os 8 blocos do ciclo | E3a, PT1 (+30); LG3, E5f (+15) |
| 09/01 sáb | **Simulado 2, só formato 324 (14h-18h, 60 q)** [G*] e 1 h de análise de erros | E5a, RL2 (+30) |
| 10/01 dom | Descanso | n/a |
| 11/01 seg | Final: RL, PT, Inglês e blocos de maior erro | revisões pendentes de C4 e C5 |
| 12/01 ter | Final: Legislação (LG1-LG5, LG7) e E5 financeiro | pendentes |
| 13/01 qua | Final: E3 (normas UFMS) e E5 (LAI, LRF, licitações) | pendentes |
| 14/01 qui | Final: E3a-E3f, Inglês [G*] e Legislação | pendentes |
| 15/01 sex | Minissimulados por área: RL 10, Leg 10, Inglês 5, Português 15 | n/a |
| 16/01 sáb | Máximo 2 h: só listas de erros. Documentos, logística, dormir cedo | n/a |
| 17/01 dom | **Provas:** 523 às 8h, 324 às 14h (edital 9.5, p. 9) | n/a |

56 das 120 revisões espaçadas caem depois de 09/01 e entram em rodízio na fase final (32 de D+30, 16 de D+15, 8 de D+7). As normas do 324 recebem prioridade lá.

## 4. Prescrição por bloco (plataforma TEC)

| Blocos | Caderno (ID TEC) | Filtro (assunto) | Qtd por bloco | Justificativa |
|---|---|---|---|---|
| LG7a, LG7b | Sem caderno confirmado | Buscar "Estatuto UFMS", "Regimento Geral", "Código de Conduta Ética" | Conforme existir | Sem dado. Material com a Zapia primeiro; se não houver questão, estudo por texto e autoexplicação |
| PT1-PT6 | 108501980 | Sintaxe; Classes; Verbos; Texto, Coesão; Ortografia, Pontuação; Concordância, Crase; Semântica; PT-R | 15-18 (PT6: 8) | Pool FAPEC de 248 q. Guardar questões novas para as revisões |
| EN1-EN3 | 108501979, [G*] guia próprio | Interpretação, cognatos; Gramática funcional | EN1 3, EN2 4, EN3 2 | O pool FAPEC (19 q) é pequeno. Reservar 10 q para os simulados. **Sem G*:** manter só as 9 q de estudo e treinar leitura de texto curto com autoexplicação, sem inventar questões |
| LG1-LG5 | 108501978 | LG1: Provimento, Remoção. LG2: Disciplinar, PAD. LG3: Licenças. LG4: Lei 9.784. LG5: CF 37-41 | 15-20 | Guia misto FAPEC e FCC. Pedir filtro FAPEC |
| RL1-RL6 | 108501981 | RL1: Razões e porcentagem. RL2: Proposicional. RL3: Diagramas, conjuntos, argumentação. RL4: Combinatória. RL5: Probabilidade. RL6: Sequências, associação, orientação | 12-15 | Questões de RL levam 3 a 4 min cada |
| E5a-E5g | 108839629 | E5a: Orçamento, Créditos. E5b: Receita, Classificação da despesa. E5c: Execução da despesa. E5d: LRF. E5e: LAI, LGPD. E5f: Organização administrativa. E5g: Gestão de pessoas | 20 | Sem contagem de folha FAPEC pura; pedir a estrutura |
| E5h, E5i | 108839629 | Licitações e Contratos (Lei 14.133) | 20 | **Inf.** (edital) |
| E5j-E5l | 108839629 | Educação Superior e Lei 13.460; Planejamento, Processos, Projetos; Arquivologia, Materiais | Até 20 | **Inf.** (edital). Sem dado de existência de questões |
| E3a-E3f | 108839643, [G*] | E3a-E3b: Graduação (Res. 430). E3c: Matrícula (IN 88). E3d: Pós (Res. 1.035). E3e: Conduta (Res. 497). E3f: Adm, Atendimento, Materiais, Manual | 15 | **Sem G*:** usar 108839643 com filtro FAPEC se existir; se não, conferir a estrutura. Nunca prometer questões das normas UFMS |
| Simulado 1 | 108839737 (523 FAPEC, 137 q) mais os guias de PT, EN, LG e RL | 60 q: PT 15, EN 5, LG 10, RL 10, E5 20 | 60 | Estilo FAPEC. Estrutura do 108839737 não obtida |
| Simulado 2 | 108839643 [G*] mais os guias gerais | 60 q: PT 15, EN 5, LG 10, RL 10, E3 20 | 60 | **Sem G*:** montar com o 108839643 e os guias gerais |
| Fase final | Os mesmos guias | Blocos de maior erro | RL 10, LG 10, EN 5, PT 15 | Evitar zerar qualquer área |

## 5. Risco de eliminação (resumo; cálculo do v1 mantido)

Com 5 alternativas (edital 9.18, p. 9), a chance de zerar por chute puro é:

| Área | Chance |
|---|---|
| Inglês (5 q) | 33% |
| RL (10 q) | 11% |
| Legislação (10 q) | 11% |
| Português (15 q) | 3,5% |
| Específicos (20 q) | 1,2% |

Isso é aritmética, não previsão. A prioridade é Inglês desde o dia 1 (EN1 em 07/12), RL desde o dia 1 e Legislação com a Lei 8.112 e a Lei 9.784. O mínimo de 50 pontos vale em cada prova (edital 10.1 e 10.2, p. 10).

## 6. Quadro de lacunas

| Lacuna | Ação | Impacto |
|---|---|---|
| Estrutura do guia 108839643 (324, 1458 q) | Zapia extrai assunto e contagem; filtro FAPEC | Reordena E3 |
| Guia próprio do proprietário (Inglês e E3) | Quando criado, informar o ID e a estrutura | Troca os marcadores [G*] |
| Estrutura do 108839737 (523 FAPEC, 137 q) e dos guias 108501980/79/78/81 | Confirmar que correspondem a eng-0054, 57, 55, 56 | Define o filtro por assunto |
| 523 além das 45 folhas | Pedir as demais folhas | Confirma 523-04 e 523-10 |
| Filtro FAPEC puro nos guias mistos | Verificar se o TEC permite | Evita estilo FCC na prática |
| Questões das normas UFMS (LG7, E3a-E3e) | Verificar se existem | Se não, estudo por texto |
| Amostras pequenas: Inglês 19, Legislação 55, RL 74, E3 28 | Declarar incerteza; reordenar após simulados | Ranking provisório |
| Perguntas ao estudante | Como prefere ser chamado? Confirma ~5 h/dia e estudo em 25/12 e 01/01? Cidade e deslocamento entre as provas? | Fecha o plano |

**Limites:** o plano é uma proposta calculada, sem estudo controlado do Método 4.2. Mapeamentos de tópicos e o ranking do 324 são inferência. O calendário foi montado à mão com revisões calculadas por script local; `study_plan.py` não foi executado.

---

## Relatório 6: Tutor 2 (plano: estruturas, v2, v2.1) (2026-12-07 16:10 UTC)

# Plano v2.1: LG1 antecipado (C1 e C2 reescritas) e comparação com `study_plan.py`

Nada gravado, sem git, sem TEC. As semanas C3 a C5 e a fase final não mudam em dias e blocos; só algumas revisões D+ mudam de rótulo. `registrar_plano` só depois de aprovação e readback.

## 1. LG1 na primeira semana

**Bloco que saiu: E3a** (Res. 430-Cograd, Graduação I, 324). Saiu de 09/12 e foi para 14/12. Foi o escolhido por três razões:
- **Fato:** o 324 não tem contagem FAPEC por norma UFMS. O eng-0051 só mostra "Direito Educacional" com 8 de 28 questões.
- **Fato:** LG1, a Lei 8.112 em provimento, é o assunto nº 1 de Legislação (11 de 55 questões, eng-0055).
- **Fato:** LG1 só pode entrar em dia sem LG7, porque são a mesma disciplina. Isso deixa a quarta ou a quinta da semana 1, nunca segunda ou terça.

LG7 continua primeiro (07 e 08/12). Graduação e Matrícula continuam como as primeiras normas do 324, na ordem E3a, E3b, E3c. Só deslocam 5, 2 e 1 dia. O E5c (execução da despesa) mantém 17/12.

**Reescrita de C1 e C2:**

| Data | Atividade | Rev |
|---|---|---|
| 07/12 seg | LG7a + EN1 [G*] | n/a |
| 08/12 ter | LG7b + RL1 | n/a |
| 09/12 qua | **LG1** (8.112 provimento, remoção) + PT1 | n/a |
| 10/12 qui | E5a + RL2 | n/a |
| 11/12 sex | Rev 4.2: LG7a, EN1, LG7b, RL1 | n/a |
| 12/12 sáb | Rev 4.2: **LG1**, PT1, E5a, RL2 | n/a |
| 13/12 dom | Descanso | n/a |
| 14/12 seg | **E3a** [G*] + PT2 | LG7a, EN1 (+7) |
| 15/12 ter | E5b + EN2 [G*] | LG7b, RL1 (+7) |
| 16/12 qua | **E3b** [G*] + RL3 | **LG1, PT1 (+7)** |
| 17/12 qui | E5c + **E3c** [G*] | E5a, RL2 (+7) |
| 18/12 sex | Rev 4.2: E3a, PT2, E5b, EN2 | n/a |
| 19/12 sáb | Rev 4.2: E3b, RL3, E5c, E3c | n/a |
| 20/12 dom | Descanso | n/a |

Em 17/12, E5c e E3c são dois "Específicos", mas de provas diferentes (523 e 324). As disciplinas continuam distintas.

**Efeito nas revisões D+7/15/30** (recalculadas por script local; só estas linhas mudam):

| Data | Antes | Depois |
|---|---|---|
| 16/12 | E3a+7, PT1+7 | LG1+7, PT1+7 |
| 21/12 | E3b+7, PT2+7 | E3a+7, PT2+7 |
| 23/12 | E3c+7, RL3+7 | E3b+7, RL3+7 |
| 24/12 | E3a+15, PT1+15, E5c+7, LG1+7 | LG1+15, PT1+15, E5c+7, E3c+7 |
| 29/12 | E3b+15, PT2+15 | E3a+15, PT2+15 |
| 31/12 | E3c+15, RL3+15 | E3b+15, RL3+15 |
| 01/01 | E5c+15, LG1+15 | E5c+15, E3c+15 |
| 08/01 | E3a+30, PT1+30 | LG1+30, PT1+30 |

- **LG1 ganha o ciclo completo** (D+7 16/12, D+15 24/12, D+30 08/01). Antes só tinha D+7 e D+15, com o D+30 absorvido pela fase final.
- **E3a perde o D+30 programado** (13/01, absorvido pela fase final). Isso afeta a norma central do 324, então E3a deve ter prioridade na fase final.
- **E3b e E3c** continuam com D+7 e D+15 programados e D+30 absorvido, como antes.
- O total absorvido não muda: 56 revisões (8 de D+7, 16 de D+15, 32 de D+30).

## 2. Comparação com `study_plan.py`

Dados do script: 42 dias (12 teoria, 10 revisão semanal, 8 consolidação, 6 revisão final, 5 descanso, 1 prova), 23 tópicos em 120 min cada e 15 revisões não alocadas. Conferi o JSON: a teoria termina em 24/12, as consolidações (28/12 a 07/01) têm só revisões, 02/01 e 04/01 saem vazios, e a revisão final cobre GER-PORT, GER-ING, GER-LEG, GER-RLM e 523-01 a 523-08.

| Tema | Script (padrão D-11) | Plano do Tutor |
|---|---|---|
| Granularidade | 1 bloco de 120 min por tópico do edital (23 no total) | 40 blocos, 20 dias de teoria até 07/01 |
| Dias de teoria | 12 (até 24/12), depois 8 de consolidação | 20, sem consolidação à parte |
| Gerais | Um bloco para cada área (Port, Ing, Leg, RLM) | PT 6, EN 3, LG 7, RL 6 |
| Ordem | Ordem do edital | Frequência FAPEC e prioridade do proprietário |
| Cobertura dos 23 tópicos | Todos uma vez | Todos (523-01 a 10 em E5a-E5l; 324-01 a 09 em E3a-E3f) |
| Revisões D+7/15/30 | 15 de 69 absorvidas (22%) | 56 de 120 absorvidas (47%) |
| Carga diária | 240 min exatos | Cerca de 4h30 a 5h na teoria, 4 h ou mais na revisão |
| Final (6 dias) | 12 blocos, sem 523-09, 523-10 e nenhum do 324 | Rodízio por erro, com prioridade ao 324 e a E3a |
| Simulados | Nenhum | 02/01 (523) e 09/01 (324) |
| Prescrição de caderno | Não existe | Guia, filtro e quantidade por bloco |
| Normas UFMS e PT-R | Não existe | LG7a, LG7b, E3a-E3f; PT-R de 60 min |
| Reprodutibilidade | Determinística e conferível | Montada à mão, revisões por script local |

**O que o script cobre e o meu plano não:**
- Reprodutibilidade e a conferência determinística do calendário.
- Mais folga para revisões: só 22% absorvidas, por terminar a teoria em 24/12.
- Respeito exato do tempo de 240 min.

**O que o meu plano cobre e o script não:**
- Profundidade por área, em especial RL e Legislação, que valem 20 pontos cada.
- Priorização por frequência FAPEC e por pontos.
- Simulados, prescrição de cadernos e normas UFMS.
- Fase final com o 324 presente.

## 3. Ajustes do Tutor sobre o padrão D-11, com justificativa

Cada ajuste está permitido pelo item 5 do documento do Método 4.2 (ajuste com justificativa e evidência).

| Ajuste | Justificativa e evidência | Custo declarado |
|---|---|---|
| Teoria em 40 blocos até 07/01, em vez de 23 | O estudante começa do zero. **Fato:** o edital p. 29 lista mais de 8 normas em Legislação e vários subtemas em RL, que não cabem em 120 min. **Fato:** eng-0054 e eng-0055 mostram vários assuntos por matéria | Mais revisões absorvidas (47% contra 22%) |
| Blocos por área ponderados por pontos e frequência | **Fato:** Legislação, RL e Específicos valem 2 pontos por questão; Português e Inglês, 1. **Fato:** FAPEC puro (eng-0054 a 0057 e o relatório do coordenador) | Amostras pequenas em Inglês, Legislação, RL e 324 |
| Ordem por prioridade, não pelo edital | Decisão do proprietário (LG7 primeiro, normas do 324 depois) e frequência FAPEC | Nenhum |
| Tempo de 4h30 a 5h por dia | O proprietário informou ≥4 h. O spec deixa o tempo da revisão a critério do Tutor | O estudante precisa confirmar o tempo |
| Simulados em 02/01 e 09/01 | Decisão do proprietário. **Inf.:** treina horário e formato; recuperação ativa tem evidência indireta (Roediger e Karpicke 2006) | Substituem a segunda metade da revisão semanal |
| Fase final com foco no 324 e em E3a | O script não programa nenhum bloco do 324 nem 523-09 e 523-10 | Depende dos erros dos simulados |
| PT-R e LG1 antecipado | Decisões do proprietário (exceção ao C2 e aprovação de hoje) | Nenhum |
| Intervalos 7/15/30 e domingos de descanso | Mantidos sem ajuste | Nenhum |

**Alternativa a avaliar com o proprietário:** se a taxa de revisões absorvidas (47%) for incômoda, dá para encerrar a teoria em 31/12, cortando os 8 blocos do C5. Isso devolveria D+7 e D+15 aos blocos de C4, mas os assuntos do C5 ficariam sem estudo. Eu não recomendo, porque os blocos de C5 incluem as normas do 324.

**Limites:** o plano é uma proposta calculada, sem estudo controlado do Método 4.2; o calendário foi montado à mão, com revisões calculadas por script local.

---

## Relatório 7: Tutor 4 (normas UFMS e prompts) (2026-12-07 16:11 UTC)

RELATÓRIO TUTOR (Aragonê) — normas oficiais do Edital PROGEP/UFMS 152/2026. Consulta em 07/12/2026. Só leitura; nenhuma consulta levou dado pessoal; nada gravado no repositório.

Edital conferido no repo (edital/INDEX.md, p. 29 e p. 45, retificação 168 p. 4):
- Conhecimentos gerais, Legislação (todos os cargos): Decreto 9.283/2018 e alterações; Estatuto (Res. 93-Coun, 28/05/2021, pid=426373); Regimento Geral (Res. 137-Coun, 29/10/2021, pid=441904).
- Código: o edital canônico traz "Código de Ética Profissional... Res. 426-Coun, 1º/04/2026, pid=593987". A retificação 168 troca para "Código de Conduta Ética dos Servidores da FUFMS (Res. 496-COUN/UFMS, 1º/04/2026, mesmo pid=593987)".
- Cargo 324 (p. 45): 430-Cograd (id=445057), IN 88-Prograd (id=547059), 1.035-Copp (id=564874), Manual de Atos Oficiais (ufms.br/manual-de-atos-e-correspondencias/), 497-Coun (id=593988). Os tópicos 324-01 (LDB, Título V, Cap. IV) e 324-08 (Lei 13.460) ficam fora desta tarefa.

ACHADO CHAVE: abri o pid=593987 e o PDF é a Res. 496-COUN/UFMS (SEI 23104.000010/2026-20, impressa em 14/04/2026). O número 426 do edital é erro de redação, corrigido pela ret. 168. A 496 revoga a Res. nº 123/2021, e não a 426. Estudar só a 496.

(1) POR NORMA: URL, abertura, vigência, confiança
Ressalva geral: baixei os PDFs do Boletim Oficial e extraí o texto com pdftotext. Todos foram ABERTOS e lidos no texto integral, exceto onde indicado. Cada PDF é uma impressão da data indicada, ou seja, a versão ORIGINAL ou republicada. Não consegui consolidar alterações posteriores. Onde o edital diz "com suas alterações", o texto vigente pode divergir.

- LG7a Estatuto, Res. 93-Coun, 28/05/2021. URL https://boletimoficial.ufms.br/ato-conteudo-normativo?pid=426373. ABERTO, texto integral (SEI 2599638, impresso em 08/06/2021, 77 "Art."). Alterações posteriores não verificadas. Confiança A para o texto de 2021 e C para "vigente hoje".
- LG7a Regimento Geral, Res. 137-Coun, 29/10/2021. URL https://boletimoficial.ufms.br/ato-conteudo-normativo?pid=441904. ABERTO, é a REPUBLICAÇÃO (*) por incorreção na Edição nº 7.659 (impressa em 29/11/2021, 98 "Art."). Revoga as Res. 78/2011, 13/2012, 52/2012, 16/2013, 93/2014, 11/2016 e outras (lista parcialmente lida). Alterações posteriores não verificadas. Confiança A para a republicação e C para "vigente hoje".
- LG7b Código de Conduta Ética, Res. 496-COUN/UFMS, 1º/04/2026. URL https://boletimoficial.ufms.br/ato-conteudo-normativo?pid=593987. ABERTO, texto integral (51 "Art."). Fundamenta-se nos Decretos 1.171/1994 e 6.029/2007. Revoga a Res. 123/2021. É o texto novo da ret. 168. Confiança A.
- LG7b Decreto 9.283/2018 (Marco Legal de CT&I). URL https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/decreto/d9283.htm. ABERTO, mas só os primeiros 100 mil de 124 mil caracteres (até o Art. 60). O trecho lido não mostra nota de alteração. Não verifiquei decretos alteradores; o edital cobra "e suas alterações". Confiança A para o texto-base e C para as alterações.
- 324 Res. 430-Cograd, 16/12/2021 (Regulamento de Graduação). URL https://boletimoficial.ufms.br/publicacao?id=445057. ABERTO (SEI 3003041, impresso em 26/12/2021, 25 pp., 121 "Art."). Revoga a Res. 550/2018. ALTERAÇÕES COMPROVADAS (só por resultados de busca, sem abrir o texto): Res. 1.053-Cograd (15/03/2024; mexe no aproveitamento de estudos e cria o art. 88-A); Res. 1.213-Cograd (24/06/2025; altera o art. 7º e revoga itens do art. 18); Res. 1.471-Cograd (2026; consta como alteradora, conteúdo não visto). Já a 1.429-Cograd (09/04/2026) apareceu nos resultados sem confirmação de que altere a 430. Fontes: https://prograd.ufms.br/legislacao/legislacao-geral-graduacao/ e https://boletimoficial.ufms.br/bse/publicacao?id=564880. O texto base é A; o vigente consolidado é C, e as alterações são B (só citadas).
- 324 IN 88-Prograd, 27/01/2025. URL https://boletimoficial.ufms.br/publicacao?id=547059. ABERTO (11 pp., 33 "Art."). Alterações não verificadas. Confiança A para o texto-base e C para "vigente hoje".
- 324 Res. 1.035-Copp, 23/06/2025. URL https://boletimoficial.ufms.br/publicacao?id=564874. ABERTO (SEI 5701360, impresso em 10/07/2025, 21 pp., 88 "Art."). Vigora desde 1º/01/2026. Revoga as Res. 458/2021 e 663/2023. Alterações não verificadas. Confiança A para o texto-base e C para "vigente hoje".
- 324 Res. 497-Coun, 1º/04/2026 (Regulamento de Conduta Estudantil). URL https://boletimoficial.ufms.br/publicacao?id=593988. ABERTO (9 pp., 25 "Art."). Revoga as Res. 73/2018 e 32/2020. Confiança A.
- 324 Manual de Atos Oficiais da UFMS, edição 2026 "Versão Final" (PDF com 81 pp. e sumário lido). URL https://www.ufms.br/manual-de-atos-e-correspondencias/ e PDF https://www.ufms.br/wp-content/uploads/2026/07/Manual-de-Atos-Oficiais-2026_Versao_Final.pdf. ABERTO só no SUMÁRIO e em fragmentos; o corpo não foi lido de ponta a ponta. A data exata de publicação não consta na página (metadado do arquivo: jul/2026). Confiança A para o sumário e B para o conteúdo.

(2) ESTRUTURA (só o que li)
- Estatuto: Tít. I Da Instituição (Cap. I natureza jurídica e abrangência; II autonomia; III finalidades e objetivos). Tít. II Ordem Econômica e Financeira (Cap. I patrimônio; II recursos financeiros). Tít. III Organização Administrativa (Administração Central: Conselho Universitário, Diretor, de Graduação, de Pesquisa e Pós, de Extensão, Assembleia Universitária, Reitoria; Conselhos e Diretorias das Unidades Setoriais). Tít. IV Regime Didático-Científico (Cap. I Ensino, com graduação e pós; II Coordenação de Curso; III pesquisa, extensão, inovação). Tít. V Comunidade Universitária. Tít. VI Diplomas, Certificados e Títulos Honoríficos. Tít. VII Disposições Gerais.
- Regimento Geral: Tít. I Disposições Preliminares. Tít. II Organização Administrativa (Cap. I a VII: Conselhos Universitário, Diretor, Graduação, Pesquisa e Pós, Extensão, Reitoria, Pró-Reitorias e Agências). Tít. III Administração Setorial (Cap. I conselhos e unidades; II direção; III colegiados de curso; IV coordenação de curso; V unidades suplementares). Tít. IV Regime Didático-Científico (Cap. I cursos de graduação; II pós-graduação; III ensino; IV pesquisa; V extensão; VI desenvolvimento institucional; VII empreendedorismo, inovação e sustentabilidade). Tít. V Comunidade Universitária. Tít. VI Títulos Honoríficos e Medalhas. Tít. VII Disposições Comuns aos Colegiados (Cap. I presidentes; II recursos). Tít. VIII Disposições Gerais. Tít. IX Finais e Transitórias.
- Código 496: Cap. I Disposições Preliminares; II Princípios e Valores; III Relacionamento com o Público; IV Convívio no Trabalho; V Contratações; VI Execução das Atividades (bens; processos); VII Audiências e Reuniões Externas; VIII Conflito de Interesses (impedimento e suspeição; eventos externos; uso da autoridade e do nome da UFMS; presentes); IX Sigilo e Segurança; X Gestão de Bens; XI Redes Sociais; XII Autoria de Iniciativas e Trabalhos; XIII Disposições Finais.
- Decreto 9.283 (até o Art. 60): Cap. I Disposições Preliminares (arts. 1-2); II Ambientes de inovação (3-10); III Participação da ICT (11-18: transferência de tecnologia; política de inovação da ICT; internacionalização); IV Inovação nas empresas (19-33: subvenção, apoio a projetos, bônus tecnológico, encomenda tecnológica); V Instrumentos de parceria (34-45: termo de outorga, ACT/PD&I, convênio); VI Alterações orçamentárias (46); VII Prestação de contas (47-60 e seguintes). Não li o final nem os capítulos seguintes.
- Res. 430: Cap. I Disposições Preliminares; II Cursos; III PPC; IV Períodos letivos; V Horário; VI Formas de ingresso; VII Estudante especial; VIII Matrícula dos ingressantes; IX Vínculo acadêmico; X Matrícula em componentes; XI Afastamento (trancamento; mobilidade); XII Perda de vínculo; XIII Oferta de disciplinas; XIV EaD em cursos presenciais; XV Lista de oferta; XVI Planos de ensino; XVII Aprovação (critério; frequência; regime especial; avaliação; recursos); XVIII Dispensa (aproveitamento de estudos; dispensa de cursar); XIX Integralização (carga horária; dilação; abreviação; colação de grau); XX Finais.
- IN 88: Cap. I Disposições Iniciais; II Documentação (geral; vagas reservadas; declaração de pendência); III Fluxo da matrícula; IV Confirmação da matrícula; V Banca de verificação da autodeclaração (pretos, pardos e indígenas, pelo título lido); VI Disposições Finais.
- Res. 1.035: Cap. I Objetivos e Organização Geral; II Criação, Implantação e Funcionamento de Curso; III Corpo Docente (composição; orientação); IV Organização Administrativa; V Turmas de Ingresso (estudantes; vagas; admissão; matrícula regular; matrícula de especial; mobilidade; reingresso); VI Renovação do vínculo, trancamento e regime especial; VII Organização Didática (componentes; língua estrangeira; convalidação de créditos; bolsas); VIII Qualificação e Defesa; IX Títulos e Diplomas; X Estágio de Docência; XI Transitórias e Finais.
- Res. 497: Cap. I Disposições Preliminares; II Sanções Disciplinares; III Deveres; IV Classificação das Infrações e Sanções; V Prescrição; VI Disposições Finais.
- Manual (sumário): 1 Redação oficial; 2 Características dos documentos; 3 Linguagem (linguagem simples); 4 Numerais; 5 Siglas; 6 Latim e língua estrangeira; 7 Atos oficiais (normativos; redação; estrutura; remissão); 8 Publicação e republicação; 9 Alteração e retificação; 10 Anulação, revogação, convalidação, tornar sem efeito; 11 Consolidação; 12 Definição e estrutura (IN, Portaria, Resolução, Estatuto/Regimento/Regulamento); 13 Anexos; 14 Correspondência (edital, exposição de motivos, ofício); 15 Pronomes de tratamento; 16 Atos de assentamento; 17 Nota técnica; 18 Parecer; 19 Referências.

(3) PROMPTS AO NOTEBOOK (formato mínimo; fonte a anexar o PDF do Boletim indicado; sem dado pessoal nem questão)
Padrão: "Assunto: X. Lacuna: o que o estudante precisa dominar para a prova FAPEC (cargos 523 e 324). Método: usar APENAS o documento anexado; citar artigo e inciso; separar regra, exceção, competência e prazo; produzir quadro de comparação, 10 perguntas de recuperação ativa com gabarito e armadilhas típicas de banca (extrapolação, troca de órgão e quantificadores); marcar 'não consta' quando faltar. Fonte: ..."
1. LG7a Estatuto. Assunto: Estatuto da UFMS (Res. 93-Coun/2021). Lacuna: natureza jurídica, autonomia, finalidades, órgãos colegiados e suas competências. Fonte: PDF pid=426373. Pedido: tabela órgão x composição x competência (Tít. III) e lista de finalidades e objetivos (Tít. I, Cap. III).
2. LG7a Regimento Geral. Assunto: Regimento Geral (Res. 137/2021, republicada). Lacuna: competências dos Conselhos, Reitoria, Pró-Reitorias e Agências, colegiados de curso e recursos. Fonte: PDF pid=441904. Pedido: quadro por conselho (Cap. I a VII) e por colegiado e coordenação (Tít. III), além do rito de recursos (Tít. VII, Cap. II). Pedir que distinga o que é do Estatuto e o que é do Regimento.
3. LG7b Código 496. Assunto: Código de Conduta Ética dos Servidores (Res. 496-COUN/2026). Lacuna: condutas esperadas e vedadas por capítulo, conflito de interesses, presentes e sigilo. Fonte: PDF pid=593987. Pedido: matriz conduta x capítulo x artigo, com ênfase em Cap. VIII (conflito de interesses, presentes, uso do nome da UFMS) e Cap. XI (redes sociais). Avisar o Notebook que a Res. 426 não é a fonte.
4. LG7b Decreto 9.283. Assunto: Marco Legal de CT&I regulamentado (Decreto 9.283/2018). Lacuna: ICT, instrumentos de parceria (termo de outorga, ACT, convênio), encomenda tecnológica e prestação de contas. Fonte: texto do planalto.gov.br (PDF) e, se possível, atos alteradores. Pedido: quadro instrumento x finalidade x partes x características.
5. 324 Graduação. Assunto: Regulamento de Graduação (Res. 430-Cograd/2021 com alterações). Lacuna: ingresso, matrícula, vínculo, trancamento, frequência, avaliação, aproveitamento e integralização. Fonte: PDF id=445057 MAIS os textos das Res. 1.053, 1.213 e 1.471 (a obter). Pedido: fluxo do ciclo do estudante e tabela de prazos, percentuais e condições, apontando artigos alterados.
6. 324 Matrícula. Assunto: IN 88-Prograd/2025. Lacuna: documentos, vagas reservadas, declaração de pendência, prazos e banca de verificação. Fonte: PDF id=547059. Pedido: checklist documental e fluxograma de prazos e responsabilidades (candidato x unidade).
7. 324 Pós stricto sensu. Assunto: Res. 1.035-Copp/2025. Lacuna: categorias de estudantes, admissão, vínculo, convalidação de créditos, qualificação e defesa. Fonte: PDF id=564874. Pedido: quadro de categorias e prazos, mais fluxo de qualificação e defesa.
8. 324 Conduta estudantil. Assunto: Res. 497-Coun/2026. Lacuna: deveres, classificação de infrações, sanções e prescrição. Fonte: PDF id=593988. Pedido: matriz infração x sanção x prescrição.
9. 324 Manual de Atos. Assunto: Manual de Atos Oficiais da UFMS (2026). Lacuna: estrutura de IN, Portaria, Resolução, Ofício, Edital, Parecer e Nota Técnica; pronomes de tratamento; redação. Fonte: PDF do manual. Pedido: modelo de estrutura por ato e quadro de erros comuns, restrito às seções 7, 9 a 14 e 15.

(4) ORDEM SUGERIDA
LG7a (Estatuto e depois Regimento) e LG7b (Código 496 e depois Decreto 9.283), todos válidos para os dois cargos. Em seguida o 324, com Graduação (430) e Matrícula (IN 88) primeiro. Depois Conduta Estudantil (497), Pós (1.035) e, por último, o Manual.

(5) RISCOS E LACUNAS
- Texto consolidado: li o texto-base (2021, 2025, 2026) e não o consolidado; falta confirmar alterações do Estatuto, do Regimento, da IN 88 e da Res. 1.035. Para a 430, o repositório da Prograd lista alterações que ainda não baixei.
- Alterações da 430 e a Res. 1.429/1.471: só citadas em resultados de busca (B no máximo).
- Decreto 9.283: li só o início (arts. 1-60); faltam o final do decreto e os decretos alteradores.
- Manual: li o sumário e fragmentos; o corpo não foi lido de ponta a ponta.
- Estrutura do Estatuto: o título do Cap. III do Tít. IV ("pesquisa, extensão, inovação...") veio truncado na extração; o dos Tít. III e V do Estatuto vem do cabeçalho extraído.
- Inconsistência do edital: o item 426 do Anexo V segue no texto canônico; vale a ret. 168 (496). O PDF do pid=593987 confirma isso.
- Ainda não testei se o Notebook consegue abrir o PDF do Boletim: peça à Zapia para anexar os PDFs em arquivo, pois muitos são impressões SEI.
- Dados de questões de prova não foram usados; nenhuma citação de artigo foi inventada.

Rascunhos locais de apoio: texto extraído em /tmp/claude-0/s/281637709838/scratchpad/ (arquivos webfetch-*.txt).

---

## Relatório 8: Tutor 4 (normas UFMS e prompts) (2026-12-07 16:18 UTC)

RELATÓRIO 2 — normas UFMS (consulta 07/12/2026; só leitura; nada gravado; sem git, sem TEC; consultas sem dado pessoal).

Método: baixei os PDFs do Boletim Oficial e extraí o texto com pdftotext, então "ABERTO" = texto integral lido. Rascunhos locais em /tmp/claude-0/s/281637709838/scratchpad/ (manual.txt e outros).

(1) ALTERAÇÕES DA RES. 430-COGRAD (Regulamento de Graduação)
Fonte de listagem: página da Prograd (https://prograd.ufms.br/legislacao/legislacao-geral-graduacao/) lista a 430, a 1.053, a 1.213 e a 1.471 como alteradoras. A 1.429 NÃO aparece nela.

a) Res. 1.053-Cograd, 15/03/2024 (publ. 20/03/2024, Boletim nº 8254). URL https://boletimoficial.ufms.br/publicacao?id=518236. ABERTO. Confiança A.
 Artigos alterados: art. 87 (aproveitamento de estudos = reconhecimento de equivalência entre componente cursado com aprovação em IES autorizada ou credenciada e componente obrigatório ou optativo da UFMS) e art. 88-A, novo (disciplina de educação profissional técnica de nível médio pode ser aproveitada se curso técnico e graduação forem da mesma área de conhecimento). Vigência: publicação.

b) Res. 1.213-Cograd, 24/06/2025 (publ. 11/07/2025, Boletim nº 8584). URL https://boletimoficial.ufms.br/bse/publicacao?id=564880. ABERTO (SEI 5704783). Confiança A. VIGÊNCIA: art. 3º diz "entra em vigor em 2 de março de 2026".
 Novas redações (NR): art. 7º (carga horária total do curso = mínima fixada pelo CNE); art. 8º §1º (componentes disciplinares em disciplinas de carga horária múltipla de 15 h); art. 13 (ano letivo = período de verão, 1º semestre, período de inverno e 2º semestre; mínimo de 200 dias letivos; módulo de até 15 semanas); art. 18 inciso I (seleção para quem concluiu o ensino médio), inciso X-A novo (permuta interinstitucional), §1º-A (Vestibular, Passe e Sisu), §2º, §3º (reingresso por processo seletivo, condicionado a vagas), §4º (portadores de diploma), §7º IV a VI (permuta interna) e §13 (permuta interinstitucional, incisos I a V); art. 23-A (mobilidade acadêmica, novo); art. 23-B (matrícula em disciplinas para revalidação de diplomas, com parágrafo único); art. 46 VIII (exclusão por reprovação em todas as disciplinas por três semestres consecutivos, ou por um semestre em cursos sem oferta de vagas para ingressantes, se a carga cursada for menor que 80%); art. 61 X a XII (plano de ensino: atendimento ao estudante, carga horária de extensão e carga EaD); art. 88 (pedido de aproveitamento ao Colegiado de Curso); art. 95 §2º (1 ECTS = 15 h na UFMS).
 Revogados (art. 2º): art. 18, incisos II, III, XIV e XV do caput; art. 18, §§ 11 e 12.

c) Res. 1.471-Cograd, 25/08/2026 (publ. 28/08/2026, Boletim nº 8872). URL https://boletimoficial.ufms.br/publicacao?id=608252. ABERTO (SEI 6623411, 2 pp.). Confiança A. Altera o "Anexo" da 430. Vigência: publicação.
 Art. 92-A novo (aproveitamento de microcertificação emitida pela UFMS ou por instituição credenciada no Protocolo de Acreditação de Microcertificações do CRIE-MS; restrito a componentes disciplinares); art. 92-B novo (dispensas dos arts. 92 e 92-A limitadas, em conjunto, a 10% da carga horária total do curso); revoga o parágrafo único do art. 92.

d) Res. 1.429-Cograd, 09/04/2026. URL https://boletimoficial.ufms.br/publicacao?id=593876. SÓ CITADA em resultado de busca. A ementa que a busca trouxe é "Institui o Programa Especial de Educação Digital e Inovadora no Ensino de Graduação", vigência na publicação. Nada indica que altere a 430, e não li o texto. Confiança B de que NÃO altera; tratar como não relacionada até abrir o PDF.
 Obs.: o texto base da 430 que li (id=445057) é o de 2021, portanto os artigos acima precisam do quadro "redação vigente" que o prompt pede. Não achei consolidado oficial. Não confirmei se outras resoluções alteram a 430 além das três (a página Prograd lista só essas).

(2) DECRETO 9.283/2018 E MANUAL
Decreto (planalto.gov.br, URL https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/decreto/d9283.htm): li da p. 100.000 em diante; juntando com o relatório anterior, cobri o texto até o fim (confiança A para estrutura, B para as notas porque a leitura veio de resumo do WebFetch).
 Estrutura dos arts. 61-84: Cap. VIII Da contratação de produtos para P&D (arts. 61-70; Seção I procedimentos especiais para dispensa de licitação de obras e serviços de engenharia de P&D, arts. 61-66; Seção II dispensa de documentação para pronta entrega, art. 67; Seção III disposições gerais, arts. 68-70); Cap. IX Importação de bens para pesquisa, desenvolvimento e inovação (arts. 71-72; o art. 71 altera dispositivos do Decreto 6.759/2009 com "(NR)": arts. 136, 147, 148, 186-E, 186-F, 245, 550 e 579-A; o art. 72 altera o título da Seção VIII do Cap. I, Tít. I, Livro V); Cap. X Disposições finais (arts. 73-84; o art. 83 revoga o Decreto 5.563/2005).
 DECRETOS ALTERADORES: a página do Planalto não traz notas "Redação dada pelo Decreto..." e a busca web não encontrou decreto que altere o 9.283. Conclusão provisória: nenhum alterador identificado (confiança B; não prova inexistência). Lacuna: não consultei a Lei 10.973/2004 nem a LC/Lei 13.243/2016.

Manual de Atos Oficiais 2026 (PDF lido por extração, 81 pp.; URL https://www.ufms.br/wp-content/uploads/2026/07/Manual-de-Atos-Oficiais-2026_Versao_Final.pdf). Li na íntegra as seções 9, 10 e 11 e trechos de 12.2, 12.4 e 15; as seções 7, 8, 12.1, 12.3, 13 e 14 li apenas pelo sumário e por amostragem (confiança A para o que li, B para o restante).
 Seção 9 Alteração: alteração por ato da mesma espécie e hierarquia; texto novo entre aspas com "(NR)"; dispositivos mantidos por linha pontilhada; ato alterado citado por espécie, número e data com "passa a vigorar com as seguintes alterações"; proibida a renumeração de artigo e parágrafo (permitida para incisos, alíneas e itens em certas hipóteses); vedado reaproveitar número de dispositivo revogado; inserção com letras maiúsculas (ex.: 88-A); epígrafe, preâmbulo e ordem de execução não podem ser alterados. 9.2 Retificação (Decreto 12.002/2024): para lapso manifesto, com "Onde se lê" e "Leia-se"; assinatura da autoridade só se o erro afetar substância ou alcance. Republicação é para incorreção em relação ao original.
 Seção 10: anulação (ilegalidade, efeito ex tunc), revogação (conveniência e oportunidade, ex nunc; ab-rogação, derrogação, expressa e tácita), convalidação (ratificação pela mesma autoridade e confirmação por outra; art. 55 da Lei 9.784/1999) e "tornar sem efeito" (só para provimento não seguido de posse em 30 dias, Lei 8.112/1990).
 Seção 11 Consolidação: reúne atos sobre a matéria com revogação formal, sem alterar o alcance normativo.
 Seção 12.4: definições de Estatuto, Regimento Geral (detalha o Estatuto), Regimento Interno e Regulamento.
 Seção 15 Pronomes de tratamento (Decreto 9.758/2019): só "senhor/senhora" com agentes públicos federais; vedados Vossa Excelência, Vossa Senhoria, doutor, ilustríssimo etc.; endereçamento só com o cargo; exceção para Poderes e entes de outras esferas.

(3) PROMPTS REESCRITOS NO ESQUEMA (validados com scripts/notebook_prompt_validator.validar, resultado PROMPT_ACEITO; execução local de leitura, sem gravação)
Limites do validador: 5 campos de texto, todos obrigatórios e nenhum a mais: topico ≤120, lacuna ≤400, metodo ≤400, exigencia_fonte ≤300, formato_saida ≤300 caracteres; o texto montado ("Rótulo: valor" por linha) ≤2000 caracteres (max_param_string_chars). Campo em linha única, sem espaço nas pontas, sem URL, sem HTML, sem dado pessoal. exigencia_fonte tem de conter "não consta" e "cite/citar/trecho"; metodo tem de conter "pergunt". Como URLs são recusadas, a fonte NÃO vai como link: o Notebook precisa já ter o PDF anexado, e o prompt só nomeia a norma.

PROMPT 5 (Graduação) — 918 caracteres, cabe sem divisão.
 topico: "Res. 430-Cograd/UFMS (Regulamento de Graduação) com alterações das Res. 1.053/2024, 1.213/2025 e 1.471/2026" (107)
 lacuna: "Distinguir texto original e texto alterado: arts. 7, 8 par.1, 13, 18 (incisos I e X-A; pars. 1-A, 2, 3, 4, 7, 13; revogados incisos II, III, XIV, XV e pars. 11 e 12), 23-A, 23-B, 46 VIII, 61 X-XII, 87, 88, 88-A, 92-A, 92-B, 95 par.2." (233)
 metodo: "Use só as fontes anexadas. Monte quadro artigo, redação vigente, resolução alteradora, data de vigência. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (prazos, percentuais, quantificadores)." (235)
 exigencia_fonte: "Cite o trecho literal do artigo e a resolução de origem; diga não consta nas fontes quando faltar; não use conhecimento externo; marque 1.213 em vigor desde 02/03/2026." (168)
 formato_saida: "Quadro em texto simples seguido das perguntas numeradas e do gabarito comentado ao final, sem resumo corrido." (109)
 Fontes a anexar (4 PDFs): Res. 430 (id=445057), 1.053 (id=518236), 1.213 (id=564880), 1.471 (id=608252). Recomendo ainda emitir um segundo prompt do mesmo tópico, em outro envio, só para o texto-base (Caps. VI a XIX), porque a lista de artigos acima cobre só o que mudou.

PROMPT DECRETO 9.283 — 964 caracteres, cabe sem divisão.
 topico: "Decreto 9.283/2018 (Marco Legal de CT&I): ICT, parcerias, encomenda, contas e contratações" (a versão com 127 caracteres foi recusada: CAMPO_LONGO_DEMAIS)
 lacuna: "Quadro dos instrumentos: termo de outorga (art. 34), acordo de parceria PD&I (arts. 35-37), convênio PD&I (arts. 38-45), encomenda tecnológica (arts. 27-33), política de inovação da ICT (arts. 14-17), prestação de contas (arts. 47-60), contratação de P&D (arts. 61-70), importação (arts. 71-72)."
 metodo: "Use só o decreto anexado. Compare os instrumentos por finalidade, partes, forma e controle. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de instrumento, de prazo ou de órgão)."
 exigencia_fonte: "Cite o trecho literal com o número do artigo; diga não consta nas fontes quando faltar; não use conhecimento externo; avise se o anexo não trouxer decretos alteradores."
 formato_saida: "Quadro em texto simples por instrumento, seguido das perguntas numeradas e do gabarito comentado, sem resumo corrido."
 Fonte a anexar: PDF do texto do Planalto. Não houve alterações identificadas; os intervalos de artigos vêm do que li (confiança B nas faixas dos Caps. II a V, retiradas do resumo anterior; conferir no PDF antes de confiar).

Alerta: cada prompt é um envio; a 1ª versão do prompt 5 já ocupa quase metade do limite de 2000, então uma lista maior de artigos exigiria dividir em dois envios.

(4) CAMPOS PARA O TUTOR ASSINAR (config/agent_command_schema.json, scripts/command_params_schema.py, scripts/notebook_prompt_validator.py)
 Campos obrigatórios do comando (todos): schema_version ("1.0"), origin ("tutor"), operation ("enviar_prompt_notebook"), destination ("notebook_estudo", fixo para essa operação), params, idempotency_key, nonce, issued_at, signature.
 params (fechado, só estes dois): prompt (string = texto canônico montado pelo notebook_prompt_validator.montar, linhas "Rótulo: valor" na ordem dos cinco campos) e prompt_sha256 (SHA-256 em UTF-8 em oito grupos de 8 hexadecimais com hífen, via hash_agrupado). notebook_prompt_validator.preparar(prompt_dict) devolve os params prontos.
 Idempotência: idempotency_key casa ^[A-Za-z0-9._:-]{8,128}$; nonce casa ^[A-Za-z0-9._:-]{16,128}$ e não pode repetir; issued_at em ISO 8601 UTC terminado em Z e dentro de 120 s de diferença do relógio do validador.
 Assinatura: ed25519 recomendada (hmac aceito), em hexadecimal, sobre JSON canônico (chaves ordenadas, separadores "," e ":", ensure_ascii falso, UTF-8, sem o campo signature); o algoritmo vem da configuração de chaves da origem, não da mensagem.
 Limites gerais: comando ≤16384 bytes, strings de param ≤2000 caracteres, profundidade ≤4; chaves proibidas em params (senha, token, cpf, enunciado, alternativas etc.) são recusadas.
 O que eu NÃO sei: onde o Tutor obtém a chave privada de assinatura e como a Zapia entrega pela via N1X/ordem; não li esse caminho e não o invento.

(5) RISCOS
- Texto vigente: li textos-base e alterações individuais, não consolidados oficiais. Estatuto, Regimento, IN 88 e Res. 1.035 podem ter alterações que não procurei (as da 430 e a 1.429 agora estão tratadas acima).
- A 1.213 só vale desde 02/03/2026 e a 1.471 desde 28/08/2026; ambas antes da prova de 17/01/2027, mas o edital cobra "com suas alterações".
- Notebook: precisa receber PDFs; links são recusados pelo validador. Várias fontes são impressões SEI de 2021 a 2026.
- Notas do Decreto vieram de resumo de ferramenta (B).

---

## Relatório 9: Tutor 2 (plano: estruturas, v2, v2.1) (2026-12-07 16:24 UTC)

Oi! 😊 Antes de tudo: como você prefere ser chamado? Quero te tratar do jeito certo daqui para a frente.

Aqui está o seu plano de estudo, versão 2.1. Vou ser direto, porque você merece clareza.

**O ponto de partida**

Faltam 41 dias para as provas de 17/01/2027, e você começa do zero. Dá para fazer um trabalho sério nesse tempo, mas não há folga para enrolar. Não prometo aprovação. O que posso prometer é um caminho organizado, com revisão no tempo certo, e que eu vou te dizer com franqueza onde você estiver atrasado.

**Riscos de eliminação**

Nota zero em qualquer das 5 áreas elimina, e você precisa de 50 pontos em cada prova.
- **Inglês:** só 5 questões. Poucas questões significam pouca margem, então começamos já hoje.
- **Raciocínio Lógico:** 10 questões, 20 pontos, e você parte do zero. Entra desde amanhã.
- **Legislação:** 10 questões, 20 pontos. Tem muita norma para pouco tempo.

Esses três ganham atenção desde a primeira semana.

**Hoje (segunda, 07/12)**
- Bloco 1: Legislação das normas da UFMS (Estatuto e Regimento Geral). Leia o texto e faça fichas curtas. O material de apoio e os prompts ao Notebook ainda não foram enviados, então por enquanto vale o texto da norma.
- Bloco 2: Inglês, interpretação de texto e falsos cognatos.
- Cada bloco tem 120 minutos: teoria e, no fim, questões do assunto.

**Amanhã (terça, 08/12)**
- Bloco 1: Legislação, Código de Conduta Ética da UFMS (a versão atual é a Resolução 496-COUN; a 426-Coun é o texto antigo) e o Decreto 9.283.
- Bloco 2: Raciocínio Lógico, razões, proporções e porcentagem.

**Como o plano funciona**

São ciclos de 7 dias: 4 de teoria, 2 de revisão e 1 de descanso. **Domingo é descanso de verdade.** Em cada dia de teoria você tem 2 blocos de 120 minutos, mais cerca de 30 a 60 minutos de revisões marcadas. Conte com cerca de 4h30 a 5h. Sexta e sábado são dias de revisão, com 4 horas ou mais.

As revisões acontecem 7, 15 e 30 dias depois de cada estudo. Revisão é recuperação ativa: fechar o material e tentar lembrar, com questões novas do mesmo assunto.

**Resumo das semanas**

| Semana | O que você estuda |
|---|---|
| C1, 07 a 13/12 | Normas UFMS, Inglês, RL, Lei 8.112 (09/12), Português, orçamento |
| C2, 14 a 20/12 | Normas do 324 (Graduação e Matrícula), Português, RL, execução da despesa |
| C3, 21 a 27/12 | LRF, LAI e LGPD, Legislação, organização administrativa, Inglês |
| C4, 28/12 a 03/01 | Pós-graduação, licitações, CF 37 a 41, Lei 9.784, gestão de pessoas |
| C5, 04 a 10/01 | Conduta estudantil, administração e atendimento, planejamento, Português |
| Fase final, 11 a 16/01 | Sem teoria nova: questões, erros e revisões |

**Simulados**
- **02/01:** simulado no formato do cargo 523, de manhã (8h às 12h), com 60 questões.
- **09/01:** simulado só no formato do 324, à tarde (14h às 18h).
Depois de cada um, 1 hora para analisar os erros. É ali que a gente descobre o que priorizar.

**As provas**

Domingo, 17/01/2027: cargo 523 de manhã (portões às 8h) e cargo 324 à tarde (portões às 14h). Os portões fecham no horário, sem exceção. Dois turnos no mesmo dia cansam, por isso a fase final inclui dormir bem. Em 16/01 você estuda no máximo 2 horas, só olhando suas listas de erros, e separa documentos e logística.

**Como usar os guias do TEC (UFMS 2027)**

Depois da teoria de cada bloco, faça as questões do assunto do bloco, filtrando por assunto. Quantidade sugerida: cerca de 15 a 20 por bloco (em RL, 12 a 15). Os guias:
- Português: 108501980
- Inglês: 108501979
- Legislação: 108501978
- Raciocínio Lógico: 108501981
- Específicos 523: 108839629
- Específicos 324: 108839643

Se o TEC permitir filtrar por banca FAPEC, use. Errou? Anote o erro e volte nele na revisão. Quando precisar de questões novas para a revisão, escolha as que você ainda não viu.

**O que ainda não sei (e vou te dizer com clareza)**
- O proprietário vai criar um guia próprio, com bancas parecidas com a FAPEC, para Inglês e para os Específicos do 324. Até lá, usamos os guias acima. Em Inglês há poucas questões FAPEC, então vamos guardar parte delas para os simulados e treinar leitura de textos curtos.
- Pode não existir questão no TEC sobre as normas da UFMS. Para elas, o plano é estudar o texto, fazer fichas e conferir sua memória sem olhar.
- Os prompts para o Notebook sobre essas normas ainda não foram enviados.
- As amostras de questões da FAPEC são pequenas em algumas áreas. A ordem de prioridade pode mudar depois dos simulados.

**Perguntas para você**
1. Como prefere ser chamado?
2. Você confirma cerca de 5 horas por dia? E dá para estudar em 25/12 e 01/01?
3. Em que cidade será a prova, e como será o deslocamento entre as duas?
4. Qual é a sua base hoje em Português, Inglês, Legislação, Raciocínio Lógico e nos Específicos de cada cargo? Com isso faço um diagnóstico inicial curto e ajusto o plano.

Você tem trabalho pela frente, e ele é possível se começar hoje. Estou com você. 💪

---

## Relatório 10: Tutor 4 (normas UFMS e prompts) (2026-12-07 16:24 UTC)

RELATÓRIO 3 — 7 prompts restantes (07/12/2026; só leitura; nada gravado; sem git). Cada prompt foi validado com scripts/notebook_prompt_validator.validar: os 7 retornaram PROMPT_ACEITO. Total montado: 830, 825, 832, 804, 815, 729 e 832 caracteres (limite 2000), nenhum campo acima do seu limite. O validador só confere forma; não confere se o artigo citado existe. Citei apenas capítulos e títulos que li.

TEXTOS COMPARTILHADOS (idênticos nos 7 prompts, salvo onde indicado)
- FONTE (exigencia_fonte): "Cite o trecho literal com o número do artigo; diga não consta nas fontes quando faltar; não use conhecimento externo."
- FS (formato_saida): "Quadro em texto simples seguido das perguntas numeradas e do gabarito comentado, sem resumo corrido."
- METODO-base: "Use só o documento anexado. Monte [QUADRO]. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)." O [QUADRO] vem em cada prompt abaixo.

TABELA
| # | Norma | Fonte (PDF) a anexar | Confiança do que li |
|---|---|---|---|
| 1 | Estatuto, Res. 93-Coun/2021 | Boletim pid=426373 (SEI 2599638) | A para o texto-base de 2021 lido na íntegra; vigência atual C (alterações não verificadas) |
| 2 | Regimento Geral, Res. 137-Coun/2021 | Boletim pid=441904 (republicação, SEI 2942032) | A para o texto da republicação; vigência atual C |
| 3 | Código de Conduta Ética, Res. 496-COUN/2026 | Boletim pid=593987 (SEI 23104.000010/2026-20) | A, íntegra; a 426 NÃO é a fonte (o edital a cita por erro, corrigido pela ret. 168); a 496 revoga a Res. 123/2021 |
| 4 | IN 88-Prograd, 27/01/2025 | Boletim id=547059 | A para o texto-base; alterações não verificadas (C) |
| 5 | Res. 1.035-Copp, 23/06/2025 | Boletim id=564874 | A para o texto-base (vigência 01/01/2026); alterações não verificadas (C) |
| 6 | Res. 497-Coun, 01/04/2026 | Boletim id=593988 | A, íntegra |
| 7 | Manual de Atos Oficiais 2026 | PDF do ufms.br (Manual-de-Atos-Oficiais-2026_Versao_Final.pdf, 81 pp.) | A só para as seções 9, 10, 11 (íntegra), 12.4 e 15 (quase integral); as seções 7, 8, 12.1, 12.3, 13 e 14 li só pelo sumário, e 12.2 só o início; o prompt não as cobre |

TEXTO EXATO DOS CAMPOS (topico, lacuna, metodo, e FONTE/FS conforme indicado)

1) ESTATUTO
- topico: "Estatuto da UFMS (Res. 93-Coun/2021): natureza, autonomia, órgãos e regime didático"
- lacuna: "Dominar o Tít. I (natureza jurídica, autonomia, finalidades e objetivos), o Tít. III (Conselho Universitário, Diretor, de Graduação, de Pesquisa e Pós, de Extensão, Assembleia, Reitoria) e o Tít. IV (ensino, coordenação de curso, pesquisa e extensão)."
- metodo: "Use só o Estatuto anexado. Monte quadro órgão, composição, competência e artigo. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."
- exigencia_fonte: FONTE. formato_saida: FS.

2) REGIMENTO GERAL
- topico: "Regimento Geral da UFMS (Res. 137-Coun/2021, republicada): conselhos, reitoria, setorial e recursos"
- lacuna: "Dominar as competências dos Conselhos (Caps. I a V do Tít. II), da Reitoria, Pró-Reitorias e Agências, os colegiados e coordenações de curso (Tít. III) e os recursos (Tít. VII, Cap. II). Distinguir o que é do Regimento e o que é do Estatuto."
- metodo: "Use só o documento anexado. Monte quadro órgão, competência e artigo. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."
- exigencia_fonte: FONTE. formato_saida: FS.

3) CÓDIGO DE CONDUTA ÉTICA (496)
- topico: "Código de Conduta Ética dos Servidores da UFMS (Res. 496-COUN/2026), não a Res. 426"
- lacuna: "Dominar condutas esperadas e vedadas por capítulo: relacionamento com o público, convívio, contratações, conflito de interesses (impedimento, suspeição, presentes, uso do nome da UFMS), sigilo, bens, redes sociais e autoria. A Res. 426 não é a fonte."
- metodo: "Use só o documento anexado. Monte matriz conduta, capítulo e artigo. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."
- exigencia_fonte: "Cite o trecho literal com o número do artigo; diga não consta nas fontes quando faltar; não use a Res. 426 nem conhecimento externo."
- formato_saida: FS.

4) IN 88-PROGRAD
- topico: "Instrução Normativa 88-Prograd/2025: matrícula de ingressantes nos cursos de graduação"
- lacuna: "Dominar documentação geral e de vagas reservadas, declaração de pendência, fluxo e confirmação da matrícula, banca de verificação da autodeclaração, responsabilidades de candidatos e unidades, prazos e pendências."
- metodo: "Use só o documento anexado. Monte checklist documental e fluxo com prazos e responsáveis. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."
- exigencia_fonte: FONTE. formato_saida: FS.

5) RES. 1.035-COPP
- topico: "Res. 1.035-Copp/2025: Regulamento da Pós-Graduação Stricto Sensu da UFMS"
- lacuna: "Dominar categorias de estudantes, admissão e matrícula (regular e especial), mobilidade, reingresso, renovação do vínculo, trancamento, regime especial, convalidação de créditos, qualificação, defesa, títulos e estágio de docência. Vigência desde 01/01/2026."
- metodo: "Use só o documento anexado. Monte quadro tema, regra, prazo e artigo. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."
- exigencia_fonte: FONTE. formato_saida: FS.

6) RES. 497-COUN
- topico: "Res. 497-Coun/2026: Regulamento de Conduta Estudantil da UFMS"
- lacuna: "Dominar deveres do estudante, sanções disciplinares, classificação das infrações, correspondência entre infração e sanção, prescrição e procedimento previsto no regulamento."
- metodo: "Use só o documento anexado. Monte matriz infração, sanção, prescrição e artigo. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."
- exigencia_fonte: FONTE. formato_saida: FS.

7) MANUAL DE ATOS (seções 9, 10, 11, 12.4 e 15)
- topico: "Manual de Atos Oficiais da UFMS 2026: alteração, retificação, revogação, consolidação, regimento e tratamento"
- lacuna: "Dominar as seções 9 (alteração e retificação), 10 (anulação, revogação, convalidação, tornar sem efeito), 11 (consolidação), 12.4 (Estatuto, Regimento, Regulamento) e 15 (pronomes de tratamento). Ignorar as demais seções."
- metodo: "Use só o documento anexado. Monte quadro conceito, regra de redação ou efeito e seção. Formule dez perguntas de recuperação ativa com gabarito e cinco pegadinhas de extrapolação (troca de órgão, prazo ou quantificador)."
- exigencia_fonte: FONTE. formato_saida: FS.

RES. 430 E DECRETO 9.283: mantidos exatamente como no Relatório 2 (prompt 5 Graduação, 918 caracteres, e prompt do Decreto, 964 caracteres, ambos PROMPT_ACEITO). MARCAÇÃO: o proprietário está verificando as alterações da 430 de forma independente. Até esse resultado chegar, o quadro "redação vigente" do prompt da 430 é de confiança A só para as Res. 1.053, 1.213 e 1.471 que li; a 1.429 segue não confirmada como alteradora (provavelmente não é). O Decreto segue sem alterador identificado (B).

ORDEM DE ENVIO: 1 Estatuto, 2 Regimento, 3 Código 496; depois 4 IN 88, 5 Res. 1.035, 6 Res. 497, 7 Manual. Os dois mantidos (430 e Decreto) entram conforme a decisão do proprietário sobre a 430.

LACUNAS E RISCOS
- Os prompts nomeiam só títulos e capítulos que li; nenhum número de artigo foi inventado, e as perguntas dependem de o Notebook abrir o PDF.
- Estatuto, Regimento, IN 88 e Res. 1.035: não procurei alterações posteriores (C para "vigente hoje").
- Manual: ainda não li na íntegra as seções 7, 8, 12.1, 12.2 (exceto o início), 12.3, 13 e 14. Se quiser prompt para elas, preciso ler primeiro; hoje o prompt as exclui de propósito.
- O validador não distingue arquivo anexado de arquivo ausente: se o PDF não estiver no Notebook, as respostas virão sem fonte.

---

## Relatório 11: Tutor 2 (plano: estruturas, v2, v2.1) (2026-12-07 16:27 UTC)

Oi! 😊 Antes de tudo: como você prefere ser chamado? Quero te tratar do jeito certo daqui para a frente.

Aqui está o seu plano de estudo, versão 2.1. Vou ser direto, porque você merece clareza.

**O ponto de partida**

Faltam poucas semanas para as provas de 17/01/2027, e você começa do zero. Dá para fazer um trabalho sério nesse tempo, mas não há folga para enrolar. Não prometo aprovação. O que posso prometer é um caminho organizado, com revisão no tempo certo, e que vou te dizer com franqueza onde você estiver atrasado.

**Riscos de eliminação**

Nota zero em qualquer das 5 áreas elimina, e você precisa de 50 pontos em cada prova.
- **Inglês:** só 5 questões. Poucas questões significam pouca margem, então começamos já no primeiro dia.
- **Raciocínio Lógico:** 10 questões, 20 pontos, e você parte do zero. Entra já no segundo dia.
- **Legislação:** 10 questões, 20 pontos. Tem muita norma para pouco tempo.

Esses três ganham atenção desde a primeira semana.

**No seu primeiro dia**
- Bloco 1: Legislação das normas da UFMS (Estatuto e Regimento Geral). Leia o texto e faça fichas curtas. O material de apoio e os prompts ao Notebook ainda não foram enviados, então por enquanto vale o texto da norma.
- Bloco 2: Inglês, interpretação de texto e falsos cognatos.
- Cada bloco tem 120 minutos: teoria e, no fim, questões do assunto.

**No segundo dia**
- Bloco 1: Legislação, Código de Conduta Ética da UFMS (a versão atual é a Resolução 496-COUN; a 426-Coun é o texto antigo) e o Decreto 9.283.
- Bloco 2: Raciocínio Lógico, razões, proporções e porcentagem.

**O calendário por data é fixo**

As datas não se mexem: as provas são em 17/01/2027, e os simulados e a fase final estão amarrados a ela. O plano foi montado para começar em 07/12/2026. Se você começar depois disso, não tem problema e não tem culpa: me diga a data real em que começou, e eu recalculo o que foi perdido, redistribuindo os blocos e as revisões. Quem te enviar este texto vai me informar o dia em que você começa.

**Como o plano funciona**

São ciclos de 7 dias: 4 de teoria, 2 de revisão e 1 de descanso. **Domingo é descanso de verdade.** Em cada dia de teoria você tem 2 blocos de 120 minutos, mais cerca de 30 a 60 minutos de revisões marcadas. Conte com cerca de 4h30 a 5h. Sexta e sábado são dias de revisão, com 4 horas ou mais.

As revisões acontecem 7, 15 e 30 dias depois de cada estudo. Revisão é recuperação ativa: fechar o material e tentar lembrar, com questões novas do mesmo assunto.

**Resumo das semanas (pelo calendário fixo)**

| Semana | O que você estuda |
|---|---|
| C1, 07 a 13/12 | Normas UFMS, Inglês, RL, Lei 8.112 (09/12), Português, orçamento |
| C2, 14 a 20/12 | Normas do 324 (Graduação e Matrícula), Português, RL, execução da despesa |
| C3, 21 a 27/12 | LRF, LAI e LGPD, Legislação, organização administrativa, Inglês |
| C4, 28/12 a 03/01 | Pós-graduação, licitações, CF 37 a 41, Lei 9.784, gestão de pessoas |
| C5, 04 a 10/01 | Conduta estudantil, administração e atendimento, planejamento, Português |
| Fase final, 11 a 16/01 | Sem teoria nova: questões, erros e revisões |

**Simulados**
- **02/01:** simulado no formato do cargo 523, de manhã (8h às 12h), com 60 questões.
- **09/01:** simulado só no formato do 324, à tarde (14h às 18h).

Depois de cada um, 1 hora para analisar os erros. É ali que a gente descobre o que priorizar.

**As provas**

Domingo, 17/01/2027: cargo 523 de manhã (portões às 8h) e cargo 324 à tarde (portões às 14h). Os portões fecham no horário, sem exceção. Dois turnos no mesmo dia cansam, por isso a fase final inclui dormir bem. Em 16/01 você estuda no máximo 2 horas, só olhando suas listas de erros, e separa documentos e logística.

**Como usar os guias do TEC (UFMS 2027)**

Depois da teoria de cada bloco, faça as questões do assunto do bloco, filtrando por assunto. Quantidade sugerida: cerca de 15 a 20 por bloco (em RL, 12 a 15). Os guias:
- Português: 108501980
- Inglês: 108501979
- Legislação: 108501978
- Raciocínio Lógico: 108501981
- Específicos 523: 108839629
- Específicos 324: 108839643

Se o TEC permitir filtrar por banca FAPEC, use. Errou? Anote o erro e volte nele na revisão. Quando precisar de questões novas para a revisão, escolha as que você ainda não viu.

**O que ainda não sei (e vou te dizer com clareza)**
- O proprietário vai criar um guia próprio, com bancas parecidas com a FAPEC, para Inglês e para os Específicos do 324. Até lá, usamos os guias acima. Em Inglês há poucas questões FAPEC, então vamos guardar parte delas para os simulados e treinar leitura de textos curtos.
- Pode não existir questão no TEC sobre as normas da UFMS. Para elas, o plano é estudar o texto, fazer fichas e conferir sua memória sem olhar.
- Os prompts para o Notebook sobre essas normas ainda não foram enviados.
- As amostras de questões da FAPEC são pequenas em algumas áreas. A ordem de prioridade pode mudar depois dos simulados.

**Perguntas para você**
1. Como prefere ser chamado?
2. Você confirma cerca de 5 horas por dia? E dá para estudar em 25/12 e 01/01?
3. Em que cidade será a prova, e como será o deslocamento entre as duas?
4. Qual é a sua base hoje em Português, Inglês, Legislação, Raciocínio Lógico e nos Específicos de cada cargo? Com isso faço um diagnóstico inicial curto e ajusto o plano.

Você tem trabalho pela frente, e ele é possível se começar logo. Estou com você. 💪
