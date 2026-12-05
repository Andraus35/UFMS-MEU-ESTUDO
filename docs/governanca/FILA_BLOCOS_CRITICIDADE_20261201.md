# Fila de blocos por criticidade e importância (auditoria de 01/12/2026; lote B4-HOOKS-AUDITORIA, PR #249)

**Natureza:** planejamento (**proposta minha, a aprovar por ele**). Nada foi construído. A auditoria do repositório de 01/12/2026 virou 3 blocos novos (B6, B7, B8), itens planejados `AUD-01` a `AUD-17` (e `PTE-01` a `PTE-04`, da ponte) em `state/BLOCOS.json` e a classificação de todos os blocos. O item ativo, a branch e o PR continuam só em `state/WORKFLOW.json`; **uma tarefa por vez**.

## Decisão dele de 01/12/2026: a ponte é a prioridade
Ele pediu que a ponte Agentes, Zapia e Gemini Notebook (B1) seja a prioridade; **depois voltamos aos blocos B6, B5, B2, B7 e B8**. Efeitos: o B1 passa à frente (ordem 3, logo depois dos blocos já validados); a dependência B2 depende de B5 **permanece** (proposta minha), mas o B1 deixa de depender do B2; a prioridade P0 do B1 é **por decisão dele** (`prioridade_por_decisao`), não pelo critério (MEDIA/ALTA). **Respostas dele no mesmo dia:** PP-05 por **hook recorrente com guardas** (item `PTE-01`); limiares de eficiência **propostos por mim e aprovados por ele** (`PTE-02`); sobre a rotulagem do PP-06 ele pediu uma **explicação simples** do que é e por que (`PTE-03`). O nome na conversa foi "Zapier"; **no repositório a integração é a Zapia**.

## Decisões dele de 01/12/2026 (perguntas automatizadas)
Limites e limiares do E111 **aprovados como propostos** (`config/ponte_amostra_limites.json` e `config/ponte_limiares_c8.json`); **tratar a causa das paradas antes da amostra** (`PTE-07`); hook com **ordem escrita pelo orquestrador** e texto derivado por código (`PTE-05` e `PTE-06`); `AUD-08` validar o bloco com os gates ok (item novo aberto depois não revoga); `AUD-09` exigir alegação estruturada; `AUD-12` adotar o consolidado oficial como canônico; `AUD-10` **esperar a ponte** (sem modo manual); PEND-08 **implementar com testes**; PEND-09 **manter como está**; `AUD-04` listar e propor, sem apagar.

## Por que os itens estão em `BLOCOS.json` e não na fila
O `state/WORKFLOW.json` está a cerca de 90 bytes do guard de folga (teste do E92: 62 KiB menos 800) e a cerca de 900 do limite do START, que **não sobe por decisão dele**. Itens novos na `work_queue` quebrariam esses testes. Por isso ficam como `planejados` e o **AUD-01** abre o próximo lote: arquiva o WORKFLOW sem enfraquecer o guard e só então promove à fila os itens que couberem, um bloco por vez. `next_task.py` mostra o primeiro planejado livre em `blocos.proximo_planejado`.

## Escalas (sem número inventado)
- **Criticidade** (dano se não for feito): CRITICA = o Tutor entrega afirmação falsa ou efeito indevido sem barreira testada, ou o fluxo de engenharia ou de estudo para; ALTA = informação oficial ou decisão desatualizada, ou frente parada; MEDIA = lacuna medida sem dano imediato; BAIXA = higiene.
- **Importância** (contribuição ao propósito: estudar por questões com qualidade até a prova de 17/01/2027): MAXIMA = é o propósito; ALTA = habilita diretamente o propósito ou a segurança do que o aluno recebe; MEDIA = melhora a confiança ou a manutenção; BAIXA = acessório.
- **Prioridade:** P0 = CRITICA, P1 = ALTA, P2 = MEDIA, P3 = BAIXA (a importância desempata dentro da mesma prioridade).
- **Ordem dos blocos:** topológica pelas dependências entre blocos (`classificacao.depende_de_blocos`), com desempate por criticidade e depois importância. Blocos já validados (4 e 3) ficam na frente só por estarem prontos.

## Fila de blocos classificada
| Ordem | Bloco | Prioridade | Criticidade | Importância | Depende de blocos | Por quê | Ação agora |
|---|---|---|---|---|---|---|---|
| 1 | `B9A-FLUXO-ESPECIFICACAO` | P0 (por decisão dele) | ALTA | MAXIMA | - | decisao dele de 02/12/2026: prioridade maxima e nenhum bloco sem o anterior validado (scripts/bloco_ordem_gate.py); especificacao do delta sobre o que ja existe (S1, S10, S14, S18, delivery_gate); so texto (E118, proposta, nada aprovado) | depois do merge do #255: FLX-A, quando ele responder DEC-FLX-1 e DEC-FLX-6 |
| 2 | `B9B-FLUXO-GATES-CODIGO` | P0 (por decisão dele) | ALTA | ALTA | B9A-FLUXO-ESPECIFICACAO | decisao dele de 02/12/2026: prioridade maxima e nenhum bloco sem o anterior validado (scripts/bloco_ordem_gate.py); codigo offline: fase por codigo, tabela evidencia para formato, mensagem como envelope da S14, analise do experimento (E118, proposta, nada aprovado) | depois de B9A validado; DEC-FLX-5 dele |
| 3 | `B9C-FLUXO-STUDIO-CANAL` | P0 (por decisão dele) | ALTA | ALTA | B9B-FLUXO-GATES-CODIGO | decisao dele de 02/12/2026: prioridade maxima e nenhum bloco sem o anterior validado (scripts/bloco_ordem_gate.py); duas operacoes do Studio no canal (contrato), um teste real, mensagem com link no app (E118, proposta, nada aprovado) | depois de B9B validado; DEC-FLX-3, DEC-FLX-4 e colagem do hook so-app |
| 4 | `B9E-POLITICA-QUESTAO` | P0 (por decisão dele) | ALTA | ALTA | - | decisao dele de 05/12/2026 (DEC-FLX-7): mudar a regra de questao do TEC como lote proprio; hoje o texto integral de questao e vetado em PRODUCT.md, agents/, S10-R3/R4, S14-R8 e no filtro de codigo; cada arquivo de contrato com aprovacao expressa dele (E118, proposta, nada aprovado) | depois do merge do #258: levantar contratos e pedir a aprovacao de cada um |
| 5 | `B4-GOVERNANCA-PRIVACIDADE` | P3 | BAIXA | MEDIA | - | validado (E88); resta so PEND-09, decisao dele sem dano imediato | manutencao: decisao dele no PEND-09 |
| 6 | `B3-FONTE-EDITAL` | P3 | BAIXA | ALTA | - | validado (E87); a continuacao esta no B7 (canonico e alerta) | nenhuma |
| 7 | `B1-PONTE` | P0 (por decisão dele) | MEDIA | ALTA | - | DECISAO DELE de 01/12/2026: a ponte Agentes, Zapia e Gemini Notebook passa a prioridade (a classificacao por criterio era P2 MEDIA/MEDIA); a dependencia do B2 que eu tinha proposto cai. n=1 por prompt; PP-05 decidido: hook recorrente com guardas | livre: PTE-01 (guardas do hook recorrente) e PTE-04 (causa da CONTA_ERRADA); PTE-02 e PTE-03 pedem ele |
| 8 | `B9D-FLUXO-MEDICAO-DADOS` | P0 (por decisão dele) | ALTA | ALTA | B9C-FLUXO-STUDIO-CANAL | decisao dele de 02/12/2026: prioridade maxima e nenhum bloco sem o anterior validado (scripts/bloco_ordem_gate.py); exportacao do TEC, guarda dos resultados e experimento N-of-1 so por codigo (E118, proposta, nada aprovado) | depois de B9C validado; DEC-FLX-2 e exportacao do TEC |
| 9 | `B6-HIGIENE-BOOTSTRAP` | P0 | CRITICA | ALTA | - | o WORKFLOW esta a cerca de 900 bytes do limite do START: o proximo item novo quebra o teste e a abertura de qualquer lote; PENDENCIAS (39 KB), ROADMAP (57 KB) e HANDOFF (51 KB) crescem sem teto | livre: AUD-01 e o proximo item da fila |
| 10 | `B5-QUALIDADE-ADVERSARIAL` | P0 | CRITICA | ALTA | B6-HIGIENE-BOOTSTRAP | os gates nao tem chamador (E71 0 PASS) e a auditoria G5.2 achou lacunas reais (C24, verificadores, ordem do plano): o Tutor pode entregar efeito ou afirmacao sem barreira testada | livre: AUD-05 a AUD-07; a ligacao do PEND-01 espera o ato dele (acao do entrada) |
| 11 | `B2-CICLO-REAL` | P0 | CRITICA | MAXIMA | B5-QUALIDADE-ADVERSARIAL | e o proposito do produto e a prova objetiva e em 17/01/2027 (47 dias em 01/12/2026) com CURRENT em E0 e zero resultados; a dependencia do B5 e proposta minha, a aprovar (gates ligados antes de dado pessoal real) | P11 nao espera ninguem (so leitura do TEC); P12 e decisao dele; AUD-10 e AUD-11 |
| 12 | `B7-EDITAL-CANONICO` | P1 | ALTA | ALTA | - | o canonico do repositorio (47 paginas) nao incorpora a retificacao 168 e o consolidado oficial (50 paginas, hash 9cc5b39e) existe; o defeito de datas do Anexo II persiste na fonte oficial; prova em 17/01/2027 | livre: AUD-15 (vigia); AUD-12 e AUD-14 sao decisao e ato dele |
| 13 | `B8-HOOKS-SESSAO` | P2 | MEDIA | ALTA | - | regra permanente dele de provar todos os hooks; a pasta oscila, o plano B some em container novo e o clone do entrada falta; o bloqueio do Stop nao foi observado | livre: AUD-16 |

**Observação sobre a ordem (blocos B6, B5, B2, B7 e B8, depois da ponte):** o B2 (ciclo real) tem a maior importância (MAXIMA), mas fica depois do B5 porque a dependência proposta é que os gates estejam ligados antes de dado pessoal real. **Essa dependência é minha, não dele**; se ele a recusar, o B2 passa à frente do B5 e do B6. O ato P11 (só leitura do TEC) não espera ninguém.

## Itens planejados por bloco

### B9A a B9D — fluxo de estudo e revisão (B9A a B9C ordem 1 a 3; B9D ordem 8, depois da Ponte por decisão dele de 05/12/2026; P0; E118)
| Item | Criticidade | Importância | Depende de | Estado ou bloqueio | Origem |
|---|---|---|---|---|---|
| **FLX-A** (B9A) Especificação e emendas propostas, só texto | ALTA | ALTA | - | planejado; bloqueado por DEC-FLX-1 e DEC-FLX-6 dele e pelo merge do #255 | E118 (02/12/2026) |
| **FLX-B** (B9B) Código offline com dados sintéticos e gates pela S14 | ALTA | ALTA | B9A validado | planejado; bloqueado por DEC-FLX-5 dele | E118 |
| **FLX-C** (B9C) Canal do Studio, teste real e mensagem com link no app | ALTA | ALTA | B9B validado | planejado; bloqueado por DEC-FLX-3, DEC-FLX-4 e a colagem do hook só-app | E118 |
| **FLX-D** (B9D) Dados do TEC e experimento N-of-1 | ALTA | ALTA | B9C validado | planejado; bloqueado por DEC-FLX-2 e pela exportação do TEC | E118 |

### B9E-POLITICA-QUESTAO (ordem 4, P0 por decisão dele; DEC-FLX-7, E118)
| Item | Criticidade | Importância | Depende de | Estado ou bloqueio | Origem |
|---|---|---|---|---|---|
| **QST-01** Levantar contratos e filtros, pesar os riscos e aplicar a regra nova um arquivo por vez, só para enunciado e alternativas de prova de banca identificada | ALTA | ALTA | - | planejado; bloqueado pelo merge do #258 e pela aprovação expressa dele por arquivo | E118 DEC-FLX-7 (05/12/2026) |

### B1-PONTE (ordem 7, P0)
| Item | Criticidade | Importância | Depende de | Estado ou bloqueio | Origem |
|---|---|---|---|---|---|
| **PTE-01** Desenho e guardas do hook recorrente do PP-05 (limite de rodadas, parada por codigo, idempotencia, orcamento, horario do runner) com testes e contraprova | ALTA | ALTA | - | entregue | decisao dele de 01/12/2026: PP-05 por hook recorrente |
| **PTE-02** Limites e limiares da ponte (E111): APROVADOS por ele em 01/12/2026 e gravados em config/ponte_amostra_limites.json e config/ponte_limiares_c8.json | ALTA | ALTA | - | aprovado (decisão dele 01/12/2026: aprovar como propostos) | decisao dele de 01/12/2026: eu proponho, ele aprova |
| **PTE-03** Material e explicacao simples da rotulagem do PP-06 (30 a 50 respostas pela rubrica do E59) e do PP-01 | MEDIA | ALTA | PTE-07 | ato dele (rotular) | pedido dele de 01/12/2026: explicar o que e e por que |
| **PTE-04** Causa da CONTA_ERRADA e da fonte sem citacao da n1i (a Zapia nao selecionou a conta do Notebook): diagnostico pelo canal de engenharia | ALTA | ALTA | - | entregue | E83: 1 de 3 conferida na n1i, causa nao investigada |
| **PTE-07** Tratar a causa das paradas primeiro: rodadas de um comando isolado repetido pelo canal N1X (n1k em diante), com contabilidade por codigo e por posicao na rodada, para testar a hipotese de ativacao fria | ALTA | ALTA | - | livre (decisão dele 01/12/2026: tratar a causa primeiro) | decisao dele de 01/12/2026: tratar a causa antes de gastar a amostra (E111) |
| **PTE-05** Texto do hook recorrente da amostra derivado por codigo (ordem com hash escrita pelo orquestrador; o hook so executa ordem valida, nao vencida e sem arquivo de parada), dentro do limite de 4000 caracteres, com guardas herdadas do N1X | ALTA | ALTA | PTE-07 | livre (decisão dele 01/12/2026: ordem pelo orquestrador) | decisao dele de 01/12/2026: ordem assinada pelo orquestrador (integridade por hash, nao autenticidade) |
| **PTE-06** Chamador do orquestrador: le registro.json, roda o decisor, grava a ordem no entrada e confere o resultado, com idempotencia e leitura de volta; a colagem unica do hook e ato dele | ALTA | ALTA | PTE-05 | ato dele: colagem unica do hook | decisao dele de 01/12/2026: eu derivo por codigo |

### B6-HIGIENE-BOOTSTRAP (ordem 9, P0)
| Item | Criticidade | Importância | Depende de | Estado ou bloqueio | Origem |
|---|---|---|---|---|---|
| **AUD-01** Folga do START: arquivar campos e itens feitos do WORKFLOW sem subir o limite (decisao dele de 01/12/2026); abre o lote promovendo os itens planejados que couberem | CRITICA | ALTA | - | livre | auditoria: WORKFLOW a cerca de 90 bytes do guard de folga (teste do E92) e 900 do limite do START |
| **AUD-02** Tetos e arquivamento de PENDENCIAS_ABERTAS, ROADMAP e HANDOFF; reduzir o START de engenharia (SIM-05) | ALTA | ALTA | AUD-01 | livre | auditoria: START de engenharia le cerca de 223 KB; PENDENCIAS sem teto |
| **AUD-03** Corrigir textos e contagens velhos (SIM-04, SIM-05, E100 fonte do horario, nota RM-06 102 IDs x E71 27 cenarios, 34 testes do runner) e travar por teste | MEDIA | MEDIA | AUD-01 | livre | auditoria: documentos desatualizados e contagens divergentes |
| **AUD-04** Inventario das 108 branches remotas e da issue 75 com candidatas a limpeza; apagar so com aprovacao expressa dele | BAIXA | BAIXA | AUD-01 | decisao dele (acao destrutiva) (decisão dele 01/12/2026: listar e propor, sem apagar) | auditoria: SIM-09 concluido mas 108 branches e issue 75 aberta |

### B5-QUALIDADE-ADVERSARIAL (ordem 10, P0)
| Item | Criticidade | Importância | Depende de | Estado ou bloqueio | Origem |
|---|---|---|---|---|---|
| **AUD-05** Testes e correcoes dos achados 1, 2, 3 e 5 em gates_entrada (limite que ignora campos de comando, verificadores vazio, plano posterior ou futuro ou igual a leitura, chaves como texto) | CRITICA | ALTA | AUD-01 | livre | E102 achados 1, 2, 3 e 5 |
| **AUD-06** Harness de mutacao reproduzivel no repositorio e guard de chamador que enxergue ligacao por contexto | ALTA | MEDIA | AUD-05 | livre | E102 achado 6: mutantes sem script e guard so por import |
| **AUD-07** Contrato dos segredos do Corretor (nomes, 64 hex, bytes.fromhex) em documento e cadastra_chaves_corretor.sh versionado com teste | ALTA | ALTA | AUD-01 | livre | auditoria: nomes so em PENDENCIAS e script so no Termux dele |
| **AUD-08** Validar o B5 (E89) pela regra decidida: bloco validado com entrega e gates com evidencia; item novo aberto depois nao revoga | MEDIA | MEDIA | - | decidido (decisão dele 01/12/2026: validar com gates ok) | auditoria: B4 validado com PEND-09 aberto, B5 mantido executado |
| **AUD-09** Exigir alegacao estruturada no Tutor: texto que cita edital, data ou regra sem alegacao fica 'nao verificado' e o Tutor avisa (gates), com testes | MEDIA | ALTA | AUD-05 | livre (decisão dele 01/12/2026: exigir alegacao estruturada) | E102 achado 4 |

### B2-CICLO-REAL (ordem 11, P0)
| Item | Criticidade | Importância | Depende de | Estado ou bloqueio | Origem |
|---|---|---|---|---|---|
| **AUD-10** Estudo guiado so depois da ponte: decidido esperar a ponte (sem modo manual); a ponte e a prioridade e o P11 segue opcional | CRITICA | MAXIMA | - | decidido (decisão dele 01/12/2026: esperar a ponte) | auditoria: prova em 17/01/2027, CURRENT em E0, zero resultados |
| **AUD-11** P9: confirmar a validade dos tokens e a proxima renovacao (aviso 04/12, vencimento 18/12) antes de qualquer janela | ALTA | ALTA | - | ato dele | auditoria: P9 consta feito, mas o bloqueio do ZAPIA-LIGAR e o roteiro P9 falam em nova renovacao |

### B7-EDITAL-CANONICO (ordem 12, P1)
| Item | Criticidade | Importância | Depende de | Estado ou bloqueio | Origem |
|---|---|---|---|---|---|
| **AUD-15** Vigia do edital ate a prova: incluir o Edital 171 e atos novos no monitor (provas em 17/01/2027) | ALTA | ALTA | AUD-01 | livre | auditoria: o monitor so conhece 3 itens da listagem da FAPEC |
| **AUD-12** Decisao dele: adotar o consolidado oficial (50 paginas, 9cc5b39e) como novo canonico | ALTA | ALTA | - | decidido (decisão dele 01/12/2026: adotar o consolidado oficial como novo canonico) | auditoria: canonico sem a retificacao 168 |
| **AUD-13** Migracao do canonico (se adotado): versao nova imutavel, reindexar chunks e indices, mover o alerta da p. 13 para a p. 14, busca sem aviso obsoleto | ALTA | ALTA | AUD-12 | livre | auditoria: consolidado tem 3 paginas a mais e o alerta mudou de pagina |
| **AUD-14** Conferencia dele no DOU e no Boletim Oficial; o alerta so fecha com publicacao oficial | MEDIA | MEDIA | - | ato dele (DOU inacessivel pelo proxy da sessao) | E93: DOU nao lido e Boletim so na pagina inicial |

### B8-HOOKS-SESSAO (ordem 13, P2)
| Item | Criticidade | Importância | Depende de | Estado ou bloqueio | Origem |
|---|---|---|---|---|---|
| **AUD-16** Preparo de sessao: conferir pasta de trabalho, plano B e clone do entrada no inicio e avisar o que falta | MEDIA | ALTA | AUD-01 | livre | E94 lacunas 1 a 3 |
| **AUD-17** Guard arma tambem antes do limite e teste sintetico do bloqueio do Stop; observar o hook de perguntas sem pedido | MEDIA | MEDIA | AUD-16 | observacao no claude real depende do uso | E94: bloqueio do Stop e perguntas sem pedido nao observados; guard arma por prompt |

## Itens que já estavam na fila e seguem nos blocos
`PEND-01`, `PEND-05` e `PEND-08` (B5); `PJ`, `RT`, `CM`, `ZAPIA-LIGAR`, `S22-PROVA-MIN`, `PP-07`, `PP-08`, `PP-09` (B2); `PONTE-PROVA`, `PP-01`, `PP-05` (decidido: hook recorrente), `PP-06`, `PP-12`, `PEND-07` (B1); `PEND-09` (B4). Nada mudou neles; os atos dele estão em `docs/governanca/E98_ROTEIRO_UNICO_ATOS_DELE.md`.

## Cobertura: cada achado da auditoria tem destino
| Achado | Destino |
|---|---|
| Validação de bloco com regra desigual (B4 validado com PEND-09 aberto; B5 mantido executado) | AUD-08 |
| Canônico do edital sem a retificação nº 168; consolidado oficial existe | AUD-12 e AUD-13 |
| ALERTA-DOC-01 persiste na fonte oficial; DOU e Boletim não lidos | AUD-14 |
| P9 consta feito, mas há nova renovação (aviso 04/12, vencimento 18/12) | AUD-11 |
| PEND-08 e PEND-09 (decisões dele) | PEND-08 e PEND-09 (já na fila) |
| Prova em 17/01/2027 e CURRENT em E0 com zero resultados | AUD-10 (e P11, P12 já na fila) |
| WORKFLOW a cerca de 90 bytes do guard | AUD-01 |
| ROADMAP 57 KB, HANDOFF 51 KB, PENDENCIAS 39 KB sem teto; START de engenharia de cerca de 223 KB | AUD-02 |
| 108 branches remotas e issue 75 aberta (o verifica_token depende dela) | AUD-04 |
| Texto velho no SIM-04 e SIM-05; E100 com decisão já tomada; RM-06 (102 IDs) x E71 (27 cenários); runner com 34 testes | AUD-03 |
| Nomes e formato dos segredos do Corretor só em PENDENCIAS; script só no Termux | AUD-07 |
| Achados 1, 2, 3 e 5 da reauditoria (limite de tamanho, verificadores vazio, ordem do plano, chaves como texto) | AUD-05 |
| Achado 4 (texto livre falso) | AUD-09 |
| Mutantes sem harness reproduzível; guard de chamador só por import | AUD-06 |
| Hooks: bloqueio do Stop, perguntas sem pedido e plano B não observados; guard arma por prompt | AUD-17 |
| Pasta de trabalho oscila; plano B some em container novo; clone do entrada ausente | AUD-16 |
| Edital nº 171 e atos novos fora do monitor | AUD-15 |
| Auditor humano ou de outra família (G5.2 aceito por ele como segunda leitura) | PEND-05 (já na fila, segue aberto) |

## Limites
Criticidade, importância e a dependência B2 depende de B5 são **julgamento meu** por leitura do repositório, não medida; o prazo de 17/01/2027 vem do Anexo II do consolidado oficial (p. 14), com o defeito de datas já registrado. Os tamanhos de arquivo são de 01/12/2026. Os itens planejados não têm entrega nem teste próprio ainda; as entregas citadas nos itens AUD-01, AUD-15 e AUD-16 (E103 a E105) **não existem**; os itens PTE ainda não têm entrega.
