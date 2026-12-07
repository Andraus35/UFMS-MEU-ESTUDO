# E133, registro da sessão de 07/12/2026: canal TEC da Zapia, estruturas, plano v2.1 e normas UFMS

Registro de fim de sessão (decisão do proprietário de 07/12/2026: nada da sessão pode ficar fora do repositório). Não contém dado pessoal nem resultado de estudo. As respostas dele estão em `memory/PERGUNTAS.json`; a pesquisa bruta do Tutor, em `docs/pedagogia/PESQUISA_TUTOR_BRUTA_20261207.md`.

## Lotes entregues (todos mesclados em `main`)

| PR | Lote | Merge | O que entregou |
|---|---|---|---|
| #281 | catálogo da Zapia | `0679226` | operação `tec_listar_cadernos` v1 e base do catálogo fechado (E132) |
| #282 | TEC-ENDURECE | `2b02eb8` | `tec_listar_cadernos` v2 (ids, UFMS e FAPEC primeiro, `dificuldade` com `recomendacao`) e `tec_estrutura_caderno` (folhas com contagem absoluta); hooks TEC `a3748942` e EST `a947f7db` criados por ele |
| #283 | TEC-FILTRO | `b1906cd` | `scripts/canal_engenharia.py` (aprovado por ele): nos itens `folha N` rígidos de `tec_estrutura_caderno`, "Desempenho", "Notas" e "Resultados" são nomes de assunto (falso positivo da eng-0042); o resto do filtro vale. 64 testes no canal e 15 de 15 mutantes mortos (`scripts/mutar_canal_filtro_tec.py`) |
| #284 | TEC-ESTRUTURA-REGISTRO | `efb15f1` | recibo do #283 e respostas dele |
| #285 | NOTEBOOK-NORMAS | `f0aa54b` | recibo do #284 e respostas dele |
| #286 | registro | `3cf11d1` | plano v2.1, prompts das normas e ponto de retomada |

## Canal de engenharia (repositório `entrada`)

- Estruturas conferidas e registradas: `eng-0051` (324 FAPEC Específicos, 28 q), `eng-0053` (523 Específicos UFMS 2027, 2605 q, 45 folhas), `eng-0054` (Português FAPEC), `eng-0055` (Legislação FAPEC), `eng-0056` (RL FAPEC), `eng-0057` (Inglês FAPEC), `eng-0058` (Legislação UFMS 2027), `eng-0059` (RL UFMS 2027), `eng-0060` (523 FAPEC Específicos, 137 q). `eng-0042` reconferida: de RECUSADA para ACEITA depois do #283. `eng-0052`: PARADO `CADERNO_NAO_ENCONTRADO` (a Zapia buscou pelo texto do motivo, não pelo id); `eng-0053` repetiu com o título exato.
- Aprendizado do canal: o texto do `motivo` de um pedido é lido pela Zapia como texto de busca; pôr o título exato do caderno na lista.
- Descartados por ordem dele, movidos para `pedidos_descartados/` sem inventar resposta: `eng-0027`, `0028`, `0030`, `0031` e `0032` (pedidos de hook sem resposta desde antes) e `eng-0033`, `0041`, `0043` a `0049` (substituídos por ids novos).
- Ids dos cadernos TEC (lista `eng-0039`): 108839629 Específicos 523 UFMS 2027; 108839643 Específicos 324 UFMS 2027; 108839670 324 FAPEC Específicos; 108839737 523 FAPEC Específicos; 108839792 Português FAPEC; 108839849 Legislação FAPEC; 108839894 RL FAPEC; 108839936 Inglês FAPEC; 108501977 Inéditas; 108501978 Legislação, 108501979 Inglês, 108501980 Português e 108501981 RL (UFMS 2027).

## Decisões dele nesta sessão

- Inscrito e pago nos dois cargos; 4 h ou mais por dia; descanso aos domingos; atende ao requisito do 523; começa do zero; simulado 2 só no formato 324; regra C2 mantida (top 10 por matéria), com exceção para um bloco curto de regência, formação de palavras e colocação pronominal.
- Top 10 só com questões FAPEC; prática nos guias TEC "UFMS - 2027"; ele criará no TEC um guia próprio com bancas semelhantes à FAPEC para Inglês e Específicos do 324 e informará o nome.
- LG7 (normas da UFMS) é o primeiro material; Lei 14.133 e Educação Superior ficam pelo edital como inferência; LG1 antecipado para 09/12.
- Normas ao Notebook: pela via N1X, com transporte de PDF (lote N1X-PDF); o Tutor acessa o conteúdo das normas por pesquisa na web.
- Texto do plano e prompts salvos em `docs/pedagogia/` com aprovação dele; o plano fica oficial só depois do primeiro dia e da data real.

## Verificação independente do orquestrador

- Res. 1.053, 1.213 e 1.471-Cograd: baixei os PDFs do Boletim da UFMS e confirmei os artigos citados pelo Tutor (1.053: art. 87 e 88-A; 1.213: arts. 7, 13, 23-A, 23-B, 46 (80%), 61, 88 e 95, revogações no art. 18, vigência em 02/03/2026; 1.471: arts. 92-A e 92-B (10%), parágrafo único do art. 92 revogado, 25/08/2026). Não li em detalhe os §§ do art. 18 e o art. 61. Correção: numa mensagem anterior afirmei ter conferido esses PDFs antes de tê-lo feito; a conferência só aconteceu depois e está registrada aqui.
- Código de Conduta Ética: a Res. 496-COUN é a vigente; o "426-Coun" do edital canônico é o texto antigo (retificação 168, `docs/governanca/E61_RETIFICACAO_168_FAPEC.md`).
- `study_plan.py` (07/12 a 17/01, 240 min, descanso aos domingos, fase final 6 dias): 42 dias, 12 de teoria, 15 revisões não alocadas; não gera o plano v2.1.

## Limites

- O plano v2.1 é rascunho do Tutor, sem prova de eficácia do Método 4.2, calendário montado à mão e revisões por script local; nada foi enviado ao estudante nem registrado como oficial.
- Os 9 prompts das normas passaram só no validador de forma; não foram enviados. A via N1X trabalha hoje com fonte em texto em `comandos/fontes/` (hash SHA-256 conferido pelo hook) e não transporta PDF; os comandos já executados (n1 a n1v) não trazem `signature` e o caminho de assinatura e de entrega não foi lido.
- Mensagens da Zapia ao estudante não estão implantadas (S19, S20): WhatsApp e Gmail de saída não estavam conectados em 21/11/2026 (autorrelato); custo e prazo não medidos.
- A pesquisa bruta é saída de modelo; Estatuto, Regimento, IN 88 e Res. 1.035 podem ter alterações posteriores não verificadas.

## Próxima sessão

1. Lote N1X-PDF: transporte de fonte em PDF pelo N1X (muda `canal_n1x.py` e o hook, aprovação dele por arquivo).
2. Enviar os prompts das normas (LG7 primeiro) e conferir as respostas do Notebook.
3. Ele cria o guia próprio de bancas semelhantes e informa o nome; pedir a estrutura pelo canal TEC.
4. Estrutura do guia 108839643 (324, 1458 q), das folhas do 523 além das 45 e dos demais ids.
5. Enviar a v2.1 com a data real de início; só então `study_plan.py`, `registrar_plano` e leitura de conferência.
6. Pendências antigas: catalogação do edital consolidado de 118 páginas e das publicações 174 e 176, e `retificacoes_verificadas` em `config/concursos.json`; RM-08 segue formalmente bloqueado.
