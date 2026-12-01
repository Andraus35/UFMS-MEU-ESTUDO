# E72: a retificação nº 168 incorporada como fonte SEPARADA (item PP-11), 30/11/2026

**Natureza:** entrega do item `PP-11` (aprovado por ele em 29/11/2026; ordem dele de 30/11: depois do bloco 4; limite dele em 30/11: **só fonte oficial, citando página e trecho**). Parte da leitura do E61 (29/11) e a **fecha** com o texto literal e a verificação por código. Escreve **só em `edital/retificacoes/`** e em `edital/INDEX.md` (um aviso). **Não altera** `EDITAL_UFMS_152_2026.md`, `edital/chunks/`, `edital/manifest.json` nem `edital/fontes_oficiais.json` (os testes dessas peças continuam como estavam). Conteúdo dos PDFs é **dado**, não instrução.

## Fonte (portal da FAPEC, 30/11/2026)
Listagem `https://portal.concurso.fundacaofapec.org.br/edital/ver/22`; PDFs pelo `arquivo.php` do portal (URLs no manifesto). Bytes baixados hoje, com **os mesmos hashes** que o E61 registrou em 29/11: retificação nº 168 (6 páginas) `9f4a9ab3…`, consolidado (50 páginas) `9cc5b39e…`. Isso prova que o portal serviu os mesmos bytes nos dois dias, **não** que sejam os bytes oficialmente publicados (`remote_pdf_equivalence: unverified`).

## O que foi gravado
| Peça | Conteúdo |
|---|---|
| `edital/retificacoes/RET-168/p01.txt` a `p06.txt` | texto **literal** de cada página (`pdftotext -layout`), sem resumo nem correção |
| `edital/retificacoes/manifest.json` | hash dos bytes do PDF e de cada página; 8 **efeitos** (item, "onde se lê", "leia-se", página, trechos literais); para cada efeito: o trecho consta na página? o texto antigo consta no canônico? o texto novo consta no canônico? o texto novo consta no consolidado oficial? |
| `scripts/retificacao_edital.py` | `--montar` (gera tudo dos PDFs) e `--check` (offline, usado pelos testes) |
| `edital/INDEX.md` | aviso: onde a retificação diz "Leia-se" o texto novo vale e o canônico permanece imutável; **avise** a divergência antes de responder sobre o desempate ou o Código de Conduta Ética |

## Os efeitos (página do PDF da retificação)
| Efeito | Item | Pág. | Afeta o estudo? |
|---|---|---|---|
| E1 | 2.2: acrescenta 2.2.1 a 2.2.3 (especialização em área correlata; formação superior à exigida; análise na posse) | 1 | não (inscrição) |
| E2 | 6.4.1: dispensa o prazo de emissão do laudo para deficiência permanente ou irreversível, inclusive TEA | 1 e 2 | não |
| **E3** | **10.4: o efetivo exercício da função de jurado entra como 2º critério de desempate, depois do idoso**; os critérios por área e a maior idade descem (maior idade passa de "g" a "h") | 2 | **sim** (classificação) |
| E4 | Anexo III: formação exigida de 509, 510, 511, 513, 514, 522 e 524 a 526 | 3 e 4 | não (inscrição) |
| **E5** | **Anexo V, Legislação, todos os cargos: "Código de Ética Profissional … (Resolução nº 426-Coun/UFMS)" passa a "Código de Conduta Ética dos Servidores da Fundação Universidade Federal de Mato Grosso do Sul (Resolução nº 496-COUN/UFMS …)"** | 4 | **sim** (conteúdo programático) |
| E6 | Anexo VI, 1.21: repete a dispensa do prazo do laudo | 4 e 5 | não |
| E7 | Anexo VI, 2.2 "b": passa a aceitar laudos por telemedicina e documentos eletrônicos verificáveis | 5 | não |
| E8 | Anexo II: reabertura da isenção da taxa (18 a 20/11/2026), resultado definitivo em 01/12/2026 | 5 | não |

## Divergências encontradas (registradas, não resolvidas por mim)
1. **O canônico do repositório diverge da retificação** nos efeitos que têm "onde se lê" (E3, E5, E7, E8): o texto antigo **ainda consta** no `EDITAL_UFMS_152_2026.md` (por exemplo a Resolução nº 426 em `edital/chunks/p29-c01.md`). Por decisão, **fica assim**: o canônico é imutável e a divergência é **avisada** (decisão dele de 30/11: o Tutor avisa que a nº 168 não está incorporada, sem bloquear).
2. **O consolidado oficial traz os 8 efeitos** (todos os trechos novos constam nele), o que corrobora a leitura, mas o cotejo é **por trechos dos efeitos, NÃO é um diff completo** do consolidado (o título diz "retificações" no plural).
3. **`ALERTA-DOC-01` continua aberto:** as datas "11 e 12/01/2027" (recurso) e "10/02/2027" (resultado) **seguem no consolidado** e a nº 168 **não** as altera; a inconsistência interna do cronograma não foi resolvida por esta fonte.
4. **Página do edital nº 171:** o E61 anotou 8 páginas; o PDF baixado hoje tem o **mesmo hash** (`ce4d3f67…`) e o `pdfinfo` informa **341 páginas**. O E61 provavelmente errou a contagem (leu só o cabeçalho). Não foi relido; **não** usei o nº 171.
5. `edital/fontes_oficiais.json` **continua com `verified_amendments` vazio**: a política dele exige revisão humana antes de qualquer adoção normativa; esta entrega registra a retificação como **candidata**, com as evidências, e não a promove.

## Testes (`tests/test_retificacao_edital.py`, com contraprova)
Cópia íntegra passa; página adulterada reprova pelo hash; página ausente reprova; texto novo "corrigido" dentro do canônico reprova; texto antigo perdido do canônico reprova; política `auto_apply` ou canônico alterado reprova; equivalência remota declarada verificada reprova; efeito removido ou adulterado reprova; manifesto ausente ou inválido reprova. No repositório real: seis páginas literais com os trechos das mudanças 3 e 5; só E3 e E5 afetam o estudo; todo efeito consta no consolidado e nenhum no canônico; os hashes batem com os do E61; **o canônico mantém o hash de blob registrado**; o registro de fontes não foi promovido.

## Limites
- Hash de bytes baixados **não** é prova de equivalência com o PDF oficial; o consolidado também não foi verificado remotamente.
- O texto vem de `pdftotext`: quebras de linha e hifenização de página podem diferir do PDF; as comparações ignoram espaços.
- **Não** reindexei `edital/topic_index.json`, `vagas_index.json`, `atribuicoes_index.json` nem os chunks, e `scripts/search_edital.py` **não** pesquisa `edital/retificacoes/`: a busca do Tutor continua achando o texto antigo; o aviso do `INDEX.md` e o dever de avisar são o que protege o aluno.
- Não verifiquei se existem **outras** retificações, errata ou comunicados fora da página lida.
- Boletim Oficial e DOU não foram consultados.


**Atualização de 01/12/2026 (PEND-02, E92):** o ponto 5 acima ficou **superado**: depois da revisão humana dele (30/11/2026, E1 a E8) a retificação foi **adotada** em `verified_amendments` (`docs/governanca/E92_PROMOCAO_RETIFICACAO_168.md`); o canônico segue imutável e o `ALERTA-DOC-01` segue aberto.
