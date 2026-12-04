# E125 — FLX-A (B9A): emendas propostas e desenho da medição do fluxo estudo (TEC) e revisão (Gemini Studio), 04/12/2026

**Estado: PROPOSTA, NADA APLICADO.** Registro de engenharia, não contrato. Entrega do item FLX-A do bloco `B9A-FLUXO-ESPECIFICACAO` (só texto). Nenhum arquivo de contrato foi tocado (`AGENTS.md`, `PRODUCT.md`, `agents/`, `S10`, `S14`, `config/agent_command_schema.json`, operações do canal). Os textos abaixo são **propostas de emenda** para ele aprovar; sem a aprovação, o contrato vigente continua valendo (aviso permanente `ST10` da rota `study`). Reaproveita o que já existe (tabela ACH-FLX do E118); aqui está **só o delta**. Tudo o que vem da Zapia é autorrelato (B).

## 1. Emenda proposta à S10 (Notebook como ferramenta do Tutor): fase de revisão só pelo Studio
Hoje a S10 cobre o Notebook **por chat** (S10-R3: prompt mínimo em campos fechados; `enviar_prompt_notebook`). **Proposta de requisito novo** (numeração sugerida S10-R12, a confirmar; **a S10-R12 já existia** ('Honestidade sobre os limites'), então a emenda foi **aplicada como S10-R13 em 04/12/2026**, depois da aprovação expressa dele):
- **S10-R13 (aplicado em 04/12/2026; proposto antes como R12).** Na **fase de revisão** o Tutor usa **só os recursos do Estúdio** do Gemini Notebook; o chat comum não conduz revisão. O chat segue permitido **só** para o teste técnico da ponte (amostra N1/G4, DEC-FLX-6 aprovada).
- **Fontes (S10-R4 mantida, sem alteração):** só texto público e oficial. **Nada do TEC entra no notebook.** Os resultados do TEC informam a **escolha de tópico e formato** (no Tutor), nunca o conteúdo do notebook.
- **Notebook privado, sem compartilhamento (S10-R5 mantida):** o link por item do Studio exige compartilhar o notebook; **fica proibido**.
- **Formatos:** os que a Zapia relatar disponíveis no Estúdio (vistos na tela dele em 02/12/2026: Resumo em Áudio, Apresentação, Resumo em Vídeo, Mapa mental, Relatório, Cartões didáticos, Teste, Infográfico); a lista **vem de um relato da Zapia conferido por código** antes de qualquer escolha, não de memória.
- **Item gerado = rascunho (D-23):** entra no ciclo de `review_provenance.py` (rascunho, verificado, entregue); só o que o Tutor **verificou** contra a fonte oficial é entregue ao estudante. Áudio e vídeo **não são verificáveis por código**: o Tutor declara o que verificou (por exemplo, o roteiro ou a transcrição, se a Zapia relatar) ou marca "não verificado".
- **Pedido ao Estúdio em campos fechados** (análogo à S10-R3): `formato` (lista), `topico` (de `config/topics.csv`) e `lacuna` (um ponto do edital), **sem texto livre**; qualquer instrução de "personalizar" do Estúdio só entra se vier destes campos.

## 2. Emenda proposta à S14-R5: um tipo de envelope para a revisão
Hoje os tipos são ORIENTACAO, RECOMENDACAO_CADERNO, LEMBRETE, COMANDO e PROMPT_NOTEBOOK. **Proposta:** acrescentar **`RECOMENDACAO_REVISAO`** (classe ORIENTACAO; entrega sem aprovação por mensagem, só gates automáticos), com **campos fechados**:
| Campo | Regra |
|---|---|
| `fase` | `ESTUDO` ou `REVISAO`, **calculada por código** (seção 4), nunca escolhida pelo modelo |
| `formato` | um dos formatos relatados como disponíveis; **só na fase REVISAO** |
| `topico` | id do `config/topics.csv` |
| `fatos` | lista curta; cada fato = campo da projeção + valor + `nivel_evidencia`; **só dado que existe** (S14-R6); lista vazia permitida |
| `interpretacao` | texto curto (limite a aprovar), **separado** dos fatos; `hipotese: true` obrigatório se não houver fato |
| `link` | enum `TEC` ou `NOTEBOOK` (nunca URL livre): `https://www.tecconcursos.com.br/` ou `https://notebook.google.com/` (lista fechada da S14-R8; `HOSTS_OK` já aceita os dois hosts) |
O `LEMBRETE` da fase de estudo usa o mesmo `link` (`TEC`). **Rótulos fixos pela renderização em código:** "Estudar questões" (estudo) e "Fazer revisão" (revisão). **Nada de botão:** ver seção 5.

## 3. PTE-10: esquema da saída do Tutor e do Coach (decisão dele, DEC-FLX-5)
Hoje `plano` e `organizacao` têm só `refs` e um `resumo` de **120 caracteres**, o que força respostas vagas (achado do Auditor, E115). **Proposta mínima, sem afrouxar os filtros:** manter o tipo e os filtros de texto (sem URL, sem texto de questão, sem dado pessoal, sem instrução embutida) e **acrescentar campos estruturados em vez de alongar o texto livre**: `fatos` (lista, mesma regra da seção 2), `interpretacao` (curta) e `proxima_acao` (um verbo de lista fechada). Limites de tamanho **a aprovar por ele** (não invento número aqui).

## 4. Fase calculada por código (reuso da projeção existente)
- **ESTUDO:** há caderno pendente em `pending_cadernos` do `state/CURRENT.json`.
- **REVISAO:** há item vencido em `pending_reviews` (padrão **7, 15 e 30 dias**, D-11, `study_plan.py`) **ou** erro recorrente justificado pelo Tutor com fato da projeção.
- Sem nenhum dos dois: **sem fase** (não inventa atividade; S14-R15, "só com atividade pendente").
- Hoje `CURRENT.json` está em **E0, zero resultados, `pending_reviews` vazio**: a fase REVISAO **ainda não ocorre**; o primeiro formato escolhido seria **hipótese a testar**.

## 5. Mensagens e botões: o que se pode afirmar
- **Botão:** nenhuma evidência (repositório e web) de que rotinas da Zapia entreguem botão. **Não afirmo.** Alternativa nativa: mensagem **no app** com **link clicável** (S14-R15: só no app).
- **Teste proposto (DEC-FLX-4):** uma mensagem sintética única no app com os dois links (texto simples e com rótulo) e **sem dado pessoal**; ele relata o que apareceu (clicável ou não, onde abre). Só com esse relato o texto "Estudar questões" e "Fazer revisão" vira o formato da mensagem.
- **Deep link do Studio:** **não verificado**; não será prometido. Possível destino: o notebook de revisão (`notebook.google.com/notebook/<uuid>`, forma que o canal já valida), com teste de onde abre.
- **Só app:** o texto do hook N1X já manda avisar só no app (PTE-14); a colagem é ato dele.

## 6. Tabela evidência → formato (HIPÓTESES, não conclusões)
O repositório só tem evidência para **recuperação ativa e prática espaçada** (S12; Rawson e Dunlosky). Para os demais formatos **não há evidência no repositório**: abaixo, o que o Tutor poderia **testar**, nunca "o melhor".
| Sinal na projeção (fato) | Formato candidato (hipótese) | Por quê (hipótese) | Evidência no repositório |
|---|---|---|---|
| erro recorrente no mesmo tópico | Cartões didáticos ou Teste | força recuperação ativa | S12 (recuperação ativa), forte |
| conceitos que se relacionam (classificações, hierarquias) | Mapa mental | mostra estrutura | nenhuma |
| volume grande de definições a consolidar | Relatório ou Resumo em Áudio | consolidação com pouco esforço de leitura | nenhuma (áudio é pouco ativo) |
| visão geral antes de revisar | Infográfico ou Apresentação | panorama | nenhuma |
| `FMT` (dependência de formato; S17-R16, proposta, colide com a taxonomia da S13-R4) | alternar formatos | testar se o formato muda o resultado | nenhuma |
| sem dado (E0) | qualquer, **marcado hipótese** | não há base | nenhuma |
O Tutor escolhe com justificativa, dizendo qual linha usou; **nenhuma linha vira recomendação "provada"** antes da medição.

## 7. Desenho da medição (N-of-1, S18-R9)
- **Princípio:** eficácia **só com medida**; efeito é hipótese (S13-R10); resultado de IA **não** é evidência de aprendizagem.
- **Intervenção:** o **formato** do Estúdio. **Unidade:** o tópico. **Rodízio** dos formatos entre tópicos de dificuldade parecida, para que a ordem não se confunda com o formato.
- **Medida principal (fora do Estúdio):** teste de recuperação **no TEC**, com **questões novas do mesmo tópico**, nos intervalos de **7, 15 e 30 dias** (D-11). O "Teste" e os cartões do Estúdio **não** são a medida principal (a ferramenta avaliaria o próprio formato).
- **Registro por observação** (sem dado pessoal; ver DEC-FLX-2): formato, tópico, nível de partida, intervalo, acerto no teste novo, tempo e tentativas **como relato dele**, e o que **não** foi medido.
- **Regra de conclusão (proposta a aprovar por ele; números NÃO inventados):** mínimo de observações **pareadas** por formato comparado e número de verificações por tópico; abaixo do mínimo o resultado é **"insuficiente"**, nunca "superior". A conclusão é **calculada por código**, e o LLM não conclui.
- **Limite grave:** a prova objetiva é em **17/01/2027** (44 dias a partir de 04/12/2026): cabe no máximo **um ciclo de 30 dias**, com poucos tópicos por formato. O resultado será **indicativo**. Confundidores que o código não elimina: tópico, exposição prévia, tempo de estudo, efeito do próprio teste, aprendizado no TEC entre as verificações.
- **Dados:** a medida precisa de resultados individuais; a política atual **não permite gravá-los** nem no repositório privado, e o repositório de dados está **inacessível** a esta sessão (DEC-FLX-2). Até lá: **só dados sintéticos** no código e relato **agregado** sem dado pessoal.

## 8. Gates de execução (reuso da S14; construção só no B9B)
O B9B constrói, **como gates da S14 e envelopes do `delivery_gate`**, os quatro pontos novos, todos com falha fechada: (1) fase por código; (2) formato dentro da lista relatada e justificativa citando uma linha da tabela (ou "hipótese"); (3) mensagem renderizada em código a partir dos campos fechados, com link da lista, canal só app e fatos só de dado existente; (4) conclusão da medição calculada por código. Cada um tem contraprova e entra na cobertura (`tests/test_cobertura_b9.py`, ACH-FLX-1, 3, 5, 8 e NEC-FLX-1 a 5).

## 9. Decisões que o FLX-A pede a ele (rótulo DEC-FLX)
- **DEC-FLX-3:** aprovar as **duas operações do Estúdio no canal** de engenharia (`notebook_studio_gerar`: notebook, `formato`, `topico`, `lacuna`, sem texto livre; `notebook_studio_relatar`: lista o que existe no Estúdio, só leitura) e a **emenda da S10** (seção 1). É mudança de contrato do canal.
- **DEC-FLX-4:** autorizar a **mensagem sintética de teste com link no app** (seção 5), sem dado pessoal.
- **DEC-FLX-5:** aprovar o **PTE-10** (seção 3) e o tipo **`RECOMENDACAO_REVISAO`** (seção 2), e decidir a **colagem do hook só-app** (3 mensagens prontas).

## 10. Limites e o que não foi verificado
Nada aqui foi aplicado nem testado em produção. Não verificado: botão na Zapia, deep link do Studio, se a Zapia gera os oito formatos, o que o TEC exporta por questão (resolução, tipo de erro, tempo) e o repositório de dados. A tabela de formatos é hipótese; a medição só vale como **indicativa** dentro do prazo. Autorrelato da Zapia (B) vale para tudo o que vier dela.
