# Pontos de provável cobrança da LG7 (normas da UFMS): ranking heurístico para a fila N1X

**Inferência do orquestrador, não dado de banca.** Não há questões FAPEC das normas da UFMS no repositório (`eng-0055` traz só leis federais e a CF); o edital 152/2026 lista as três normas sem detalhar tópicos. O ranking vem de `scripts/n1x_fila.py --listar --ranquear` (`pontuar`): números, prazos e mandatos (4), composição e competência de órgãos (3), vedações e deveres (2), exceções e permissões (2), enumerações (1). Só entram dispositivos que cabem no formato do conferidor (até 380 caracteres, 2 frases). **O Tutor revisa e pode reordenar; nada vai ao estudante sem essa revisão.**

Já conferidos no primeiro lote: Estatuto art. 1º § 3º e art. 3º; Regimento art. 8º, art. 12 § 1º e art. 18 § 1º; Código arts. 7º, 8º e 22 § 1º (e `n1ak` Estatuto art. 1º § 2º).

## Estatuto da UFMS (Res. 93-Coun/2021): 23 candidatos, 10 primeiros

| # | Dispositivo | Pontos | Critérios | Início do texto |
|---|---|---|---|---|
| 1 | Art. 32, § 1º | 9 | numero_prazo_mandato, composicao_competencia_orgao, excecao_ou_permissao | § 1º O Reitor e o Vice-Reitor terão mandato de quatro anos, contados das respectivas posses, sendo permitida u… |
| 2 | Art. 32, § 3º | 5 | composicao_competencia_orgao, excecao_ou_permissao | § 3º Os detentores de Cargos de Direção serão nomeados e exonerados, ad nutum, pelo Reitor, exceto nos casos d… |
| 3 | Art. 66, § 2º | 5 | vedacao_obrigacao, composicao_competencia_orgao | § 2º Fica vedada a participação como membro no Colégio Eleitoral de candidatos ao cargo de Reitor ou Vice-Reit… |
| 4 | Art. 66, § 4º | 5 | vedacao_obrigacao, composicao_competencia_orgao | § 4º A lista tríplice de Reitor deverá ser enviada ao Conselho Universitário para aprovação do encaminhamento … |
| 5 | Art. 66, § 5º | 5 | vedacao_obrigacao, composicao_competencia_orgao | § 5º A lista tríplice de Vice-Reitor deverá ser enviada ao Conselho Universitário para aprovação do encaminham… |
| 6 | Art. 1º, § 4º | 3 | composicao_competencia_orgao | § 4º A distribuição de recursos orçamentários e respectiva disponibilidade financeira para o custeio das Unida… |
| 7 | Art. 32, § 2º | 3 | composicao_competencia_orgao | § 2º Nos casos de impedimento do Reitor e do Vice-Reitor, a Reitoria será exercida por um Pró-Reitor pertencen… |
| 8 | Art. 42, § 2º | 3 | composicao_competencia_orgao | § 2º Os cursos de graduação poderão ser oferecidos nos períodos diurno e noturno, considerados o grau de compl… |
| 9 | Art. 50, § 2º | 3 | composicao_competencia_orgao | § 2º O Coordenador de Curso será substituído, em suas faltas ou impedimentos eventuais, por um dos professores… |
| 10 | Art. 51, § 2º | 3 | composicao_competencia_orgao | § 2º O Coordenador de Curso de Pós-Graduação stricto sensu será substituído, em suas faltas ou impedimentos ev… |

## Regimento Geral da UFMS (Res. 137-Coun/2021): 20 candidatos, 10 primeiros

| # | Dispositivo | Pontos | Critérios | Início do texto |
|---|---|---|---|---|
| 1 | Art. 18, § 2º | 11 | numero_prazo_mandato, vedacao_obrigacao, composicao_competencia_orgao, excecao_ou_permissao | § 2º O Presidente da Comissão Acadêmica Local de Curso deverá ser um de seus membros docentes, designado pelo … |
| 2 | Art. 86, § 1º | 9 | numero_prazo_mandato, composicao_competencia_orgao, excecao_ou_permissao | § 1º O membro de Órgão Colegiado, Dirigente ou Coordenador de Curso que assumiu Cargo ou Função para complemen… |
| 3 | Art. 86, § 2º | 9 | numero_prazo_mandato, composicao_competencia_orgao, excecao_ou_permissao | § 2º O membro de Órgão Colegiado ou Dirigente ou Coordenador de Curso que renunciou ao segundo mandato, indepe… |
| 4 | Art. 81, § 1º | 7 | numero_prazo_mandato, composicao_competencia_orgao | § 1º Vetada uma resolução, o Presidente convocará o Órgão Colegiado para, no prazo máximo de trinta dias da pu… |
| 5 | Art. 81, § 2º | 7 | numero_prazo_mandato, composicao_competencia_orgao | § 2º A rejeição do veto em votação aberta por, pelo menos, dois terços da totalidade dos membros do Órgão Cole… |
| 6 | Art. 12, § 3º | 6 | numero_prazo_mandato, excecao_ou_permissao | § 3º O mandato dos representantes será de dois anos, permitida uma recondução por igual período.… |
| 7 | Art. 70, § 1º | 6 | numero_prazo_mandato, excecao_ou_permissao | § 1º Nenhum Conselheiro poderá deixar de votar, salvo nos casos em que tenha interesse pessoal direto ou que e… |
| 8 | Art. 70, § 3º | 6 | numero_prazo_mandato, vedacao_obrigacao | § 3º O quórum deverá ser apurado pelo presidente no horário previsto para o início da reunião, mediante confir… |
| 9 | Art. 70, § 4º | 6 | numero_prazo_mandato, vedacao_obrigacao | § 4º Se, decorridos trinta minutos do horário previsto para o início da reunião, não houver quórum, o Presiden… |
| 10 | Art. 70, § 2º | 5 | composicao_competencia_orgao, excecao_ou_permissao | § 2º No interesse do Órgão Colegiado, a participação de membros poderá ser por meio eletrônico síncrono.… |

## Código de Conduta Ética dos Servidores da UFMS (Res. 496-COUN/2026): 33 candidatos, 10 primeiros

| # | Dispositivo | Pontos | Critérios | Início do texto |
|---|---|---|---|---|
| 1 | Art. 31, § 1º | 6 | vedacao_obrigacao, composicao_competencia_orgao, lista_ou_enumeracao | § 1º Nos casos em que o presente ou benefício não possa, por qualquer motivo, ser recusado ou devolvido sem ôn… |
| 2 | Art. 35, § 3º | 5 | vedacao_obrigacao, composicao_competencia_orgao | § 3º O servidor deverá comunicar imediatamente à chefia imediata e aos setores competentes qualquer indício ou… |
| 3 | Art. 36, § 1º | 5 | vedacao_obrigacao, composicao_competencia_orgao | § 1º O servidor deverá evitar e impedir, sempre que possível, a presença de pessoas não autorizadas em locais … |
| 4 | Art. 45, § 3º | 5 | composicao_competencia_orgao, excecao_ou_permissao | § 3º A Comissão de Ética da UFMS poderá, ainda, adotar outras medidas para evitar ou sanar desvios éticos, sug… |
| 5 | Art. 40, § 5º | 4 | vedacao_obrigacao, excecao_ou_permissao | § 5º É vedado ao servidor armazenar, tratar ou compartilhar, em dispositivos pessoais, dados pessoais sensívei… |
| 6 | Art. 18, § 1º | 3 | composicao_competencia_orgao | § 1º Entende-se como particular todo aquele que, mesmo ocupante de cargo ou função pública, solicite audiência… |
| 7 | Art. 18, § 3º | 3 | vedacao_obrigacao, lista_ou_enumeracao | § 3º O servidor deverá zelar para que seja mantido, na unidade administrativa, registro específico das audiênc… |
| 8 | Art. 7º | 3 | vedacao_obrigacao, lista_ou_enumeracao | Art. 7º O atendimento ao público deverá ser prestado com agilidade, presteza, boa-fé, qualidade, urbanidade, c… |
| 9 | Art. 30, § 2º | 2 | excecao_ou_permissao | § 2º É permitida a utilização da identificação funcional em substituição ao documento de identidade civil, nos… |
| 10 | Art. 31, § 2º | 2 | excecao_ou_permissao | § 2º O servidor poderá aceitar convites para eventos sociais, culturais, acadêmicos ou esportivos de caráter i… |

## Como rodar

`python scripts/n1x_fila.py --rodar lista.json --texto <norma.txt> --entrada <clone do entrada> --efetivar --saida relatorio.json`, com `lista.json` = `[{"norma": "...", "rotulo": "Art. 32, § 1º"}]` tirada da tabela acima ou da lista do Tutor. Uma rodada por vez, até 2 tentativas.
