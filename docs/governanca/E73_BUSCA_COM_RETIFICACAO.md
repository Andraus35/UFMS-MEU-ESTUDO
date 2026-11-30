# E73: a busca do edital avisa os trechos retificados (item BUSCA-RETIFICACAO), 30/11/2026

**Natureza:** entrega do item `BUSCA-RETIFICACAO` (pedido dele de 30/11/2026, na pergunta automatizada sobre a busca do Tutor; gate G3.3 do bloco 3, **proposto** e a aprovar por ele). Resolve o limite que o E72 deixou aberto: a busca devolvia só o texto antigo, protegida por um aviso no `edital/INDEX.md` que um agente apressado pode não ler. **Não altera** o edital canônico, os chunks, os índices nem `edital/fontes_oficiais.json`.

## O que mudou
| Peça | Comportamento |
|---|---|
| `scripts/retificacoes_busca.py` (novo) | Compara cada chunk devolvido com o "onde se lê" dos efeitos da retificação (`edital/retificacoes/manifest.json`, sem espaços) e acrescenta **`aviso_retificacao`** ao resultado: efeito, item, página da retificação, texto antigo, **texto novo**, `afeta_estudo`, caminho da fonte e o status "fonte separada, NÃO incorporada ao canônico, revisão humana pendente". Manifesto ilegível não cala: o resultado traz `status: indisponivel`. |
| `scripts/search_edital.py` | Só um gancho aditivo: toda saída JSON passa por `anotar`; `--page N` imprime o aviso antes do texto da página retificada (página sem retificação sai **idêntica** a antes); `--retificacoes` lista os 8 efeitos. A busca em si (BM25, tópicos, rotas estruturadas) **não mudou**. |

## Quais trechos geram aviso (leitura de 30/11/2026, travada por teste)
| Chunk | Página | Efeito |
|---|---|---|
| `p10-c01` | 10 | E3: desempate (item 10.4) |
| `p13-c01` | 13 | E8: cronograma da isenção (Anexo II) |
| `p29-c01` | 29 | E5: Código de Conduta Ética (Anexo V, Legislação) |
| `p46-c01` | 46 | E7: laudos por telemedicina (Anexo VI) |

## Testes (`tests/test_busca_retificacao.py`, com contraprova)
Cada chunk retificado recebe o efeito certo e **só** ele (varredura de todos os chunks); todo efeito com texto antigo cai em algum chunk (se um "onde se lê" ficar partido entre chunks, o teste acusa); o aviso traz texto novo, página, fonte existente e status; texto sem trecho retificado não gera aviso; **manifesto ilegível avisa "indisponível" em vez de calar**; `anotar` percorre listas e dicts aninhados, só toca chunks do canônico e preserva o resto; chunk inexistente não quebra; pela CLI: a busca por "Código de Ética Profissional" marca só o `p29-c01`, uma busca sem trecho retificado não ganha campo novo, `--page 10` começa com o aviso e mantém o texto, `--page 1` sai idêntica, a rota do Anexo V marca o E5, `--retificacoes` lista E1 a E8, e os chunks não ganharam o campo.

## Limites (honestos)
- **Efeitos que só ACRESCENTAM texto não geram aviso:** E1, E2, E4 e E6 não têm "onde se lê" para casar (incluem os itens 2.2.1 a 2.2.3, a dispensa do prazo do laudo, o Anexo III e o 1.21 do Anexo VI). Quem estuda por esses itens **não é avisado** pela busca; continua valendo o aviso do `INDEX.md` e o dever do Tutor de avisar.
- O casamento é por **texto exato** sem espaços: um "onde se lê" **partido entre** dois chunks não casa em nenhum (hoje os quatro casam, travado por teste); uma mudança de redação no canônico (que é imutável) quebraria o casamento e o teste acusaria.
- `E3` casa o texto curto "g) tiver maior idade."; hoje só o `p10-c01` o contém, mas um chunk novo com a mesma frase geraria aviso falso (o teste de varredura acusaria).
- Os **índices** (`topic_index.json`, `vagas_index.json`, `atribuicoes_index.json`) não foram reindexados, e a busca **não pesquisa o texto** da retificação como fonte (só avisa); o texto novo aparece no aviso, não como resultado rankeado.
- O aviso **não** substitui revisão humana: `verified_amendments` segue vazio.
