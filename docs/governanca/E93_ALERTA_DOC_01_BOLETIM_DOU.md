# E93 — ALERTA-DOC-01: leitura das fontes oficiais (Boletim, DOU, FAPEC) em 01/12/2026 (PEND-03; PR #248)

**Natureza:** leitura de fonte, sem alterar `edital/fontes_oficiais.json`, o canônico nem os índices. **Conclusão: o `ALERTA-DOC-01` segue ABERTO**; nenhuma publicação oficial lida altera as datas. Textos baixados são dados não confiáveis; nenhum candidato foi registrado.

## O que foi lido (01/12/2026, ~10h UTC; download pelo proxy da sessão, seguindo o redirecionamento do `arquivo.php` para o armazenamento da FAPEC)
Listagem em `https://portal.concurso.fundacaofapec.org.br/edital/ver/22`: **3 itens**, os mesmos de 29/11 (25/11 nº 171 isenção; 17/11 nº 168 retificação; 30/10 edital de abertura consolidado com retificações).

| Item | PDF (arquivo) | Bytes | SHA-256 | Páginas |
|---|---|---|---|---|
| Edital nº 171 (resultado das isenções) | `405e3704…99e0.pdf` | 7.332.787 | `ce4d3f674f0ca1c96a0121ece40f175d898920449d9f7f9a1ed080239aab559b` | 341 |
| Edital nº 168 (retificação do nº 152) | `387ac1ca…5b1a.pdf` | 103.657 | `9f4a9ab31c35f744f0caf63b899c7dece735762a82b4e5eaa2192d726550daec` | 6 |
| Edital nº 152 consolidado com retificações | `3e2d0c56…a8.pdf` | 641.511 | `9cc5b39e5697c5695714ec6d819e6507daf835121ba078f27b9041aa198532ef` | 50 |

Também: o PDF do edital original em `www.ufms.br/wp-content/uploads/2026/10/SEI_6775306_Edital.pdf` (640.828 bytes) tem SHA-256 `c758bb421ad848bf76757f6ece7a7b786e80e45123b80c3e01a13d0985f09675`, **igual** ao `original_pdf_sha256` do canônico. O hash da nº 168 é o mesmo de `RET-168.pdf` (30/11 e 01/12).

## Evidência sobre o ALERTA-DOC-01
- **Edital consolidado, Anexo II (Cronograma), p. 14 do PDF (rodapé "SEI 23104.030868/2026-19 / pg. 14"):** "Divulgação do resultado preliminar do procedimento de Heteroidentificação, confirmação documental PPIQ e das análises das inscrições na condição de PcD. **10/02/2027**" e "Período de recurso do resultado preliminar do procedimento de heteroidentificação e confirmação documental PPIQ da análise das inscrições na condição de PcD. **11 e 12/01/2027**". **A anomalia persiste na versão consolidada oficial** (o alerta cita a p. 13 do canônico de 47 páginas; o consolidado tem 50, e o Anexo II está na p. 14).
- **Edital nº 168 (6 páginas):** nenhuma ocorrência de "heteroidentifica" com resultado ou recurso; não altera essas datas (coerente com o E92).
- **Edital nº 171:** trata do resultado das isenções (prazo de recurso de 25 a 26/11/2026); sem ocorrência de "cronograma", "retifica", "11 e 12/01" ou "10/02/2027" no texto.

## O que NÃO foi provado
- **Boletim Oficial da UFMS** (`boletimoficial.ufms.br`, resposta 200): a página inicial foi lida e **não** cita os editais 152, 168 ou 171; **o arquivo de publicações não foi percorrido**, então a ausência **não** prova que não exista ato.
- **DOU** (`www.in.gov.br`): **inacessível** pelo proxy da sessão (sem resposta); nada foi lido. Falta a leitura dele ou de outro caminho.
- **Equivalência dos bytes baixados com o PDF oficial:** o hash prova só os bytes que esta sessão recebeu (a nº 168 e o edital original coincidem com leituras anteriores; os outros dois são a primeira leitura). A listagem não oferece hash oficial.
- Não há evidência de que a data correta seja 11 e 12/02/2027 ou outra: **não corrigir** sem publicação oficial identificada (regra do alerta).

## Efeito e próximos passos
`ALERTA-DOC-01` permanece `unresolved_source_inconsistency`; o Tutor continua a **avisar** o aluno. Se ele quiser fechar o alerta, é preciso a publicação oficial que declare a correção; o validador exige que a retificação o declare e que a revisão humana o cite. Opcional dele: conferir o Boletim e o DOU e os bytes dos três PDFs com a fonte oficial.

## Acréscimo de 01/12/2026 (tarde): pesquisa na web e no site da FAPEC (pedido dele)
- **Listagem da FAPEC** (`portal.concurso.fundacaofapec.org.br/edital/ver/22`, lida hoje, 5 itens): além dos 3 de antes, **dois editais de 01/12/2026**: **nº 174** e **nº 176**.
- **Edital nº 174** (PDF `6a093ef2…1a1f.pdf`, 2 páginas, SHA-256 `0af4b7437091ac28ac61c4fa104ab9b1822e3235ada3a35889b8b0aa72a1136f`, SEI 6842564, assinado em 01/12/2026 14:09): retifica o **item 7 (PPIQ)** do 152: na alínea a), troca "e" por "ou" ("Documento de identificação civil... com indicação de pertencimento étnico; ~~e~~ ou"). **Não altera datas.**
- **Edital nº 176** (PDF `039a259c…6dc1.pdf`, 257 páginas, SHA-256 `4c49eb09da933c662b1d61a190ae2641ddf27766d111615cf15c31202161e801`, SEI 6844252): resultado **definitivo das isenções**; **quem teve a isenção indeferida deve pagar a taxa até 07/12/2026**, senão é excluído. Busca de "cronograma", "recurso", "heteroidentifica", "11 e 12" e "10/02/2027": **sem ocorrência**. Só os termos foram buscados; as 257 páginas (listas com nomes de terceiros) **não foram lidas nem guardadas**.
- **Inscrições:** 04/11/2026 08:00 a 04/12/2026 23:59 (página da FAPEC). A página **não mostra cronograma nem data de prova**.
- **Web (buscador):** nenhuma retificação do 152/2026 além das da FAPEC; agregadores (ValorFinal) reproduzem a mesma anomalia do Anexo II (recurso 11 e 12/01/2027, resultado 10/02/2027), **terceiros, não confirmação**. Dois links do Boletim da UFMS (ids 577747 e 577726) eram de outros editais (fiscais 2025 e mestrado e doutorado 2026/1).
- **Conclusão:** `ALERTA-DOC-01` **segue ABERTO**; decisão dele: manter aberto e avisar. **Não provado:** DOU e arquivo do Boletim (inacessíveis); equivalência de bytes com o oficial; as 257 páginas do nº 176.
