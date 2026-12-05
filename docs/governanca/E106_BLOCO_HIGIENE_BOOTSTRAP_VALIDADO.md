# E106 — Validação do bloco B6-HIGIENE-BOOTSTRAP, 05/12/2026

**Registro de engenharia, não contrato.** Entrega de validação do bloco `B6` (itens AUD-01 a AUD-04), PRs #254 (AUD-01), #264 (AUD-02, já mesclado) e #266 (AUD-03, AUD-04 e esta validação). CI e head exato entram no recibo do merge. Validado por decisão dele em 05/12/2026 "com os limites declarados".

## Gate por gate
- **G6.1** (o WORKFLOW ganha folga medida por teste sem subir o limite do START): **PASS.** AUD-01 (E103): formato canônico e prioridades feitas arquivadas; `tests/test_workflow_format.py` exige o formato e a folga de 12 KB em 64 KiB. Hoje o WORKFLOW tem cerca de 54,7 KB. Limite do START **não subiu**.
- **G6.2** (teto por teste para PENDENCIAS_ABERTAS, ROADMAP e HANDOFF e leitura seletiva do START): **PASS PARCIAL.** Tetos aprovados por ele (45.000, 30.000 e 50.000 bytes) e arquivamento sem perda em `docs/arquivo/` (AUD-02, E104), com `tests/test_tetos_documentos.py`. **A leitura seletiva do START por código NÃO foi feita** (mudaria o contrato de START do `AGENTS.md`); fica como lote próprio com aprovação dele por arquivo.
- **G6.3** (textos e contagens desatualizados acusados por teste de coerência, com contraprova): **PASS.** AUD-03 (E105) e `tests/test_textos_corrigidos_aud03.py`: SIM-04 e SIM-05 marcados como superados, E100 com a decisão do horário, RM-06 x E71 explicado, runner com 34 testes.

## AUD-04 (inventário, E107)
Inventário feito: 108 branches além da `main`; **1** contida na `main` sem finalidade de arquivo (`ccr-eb485ab2-i6bdf9`), 29 `archive/pre-saneamento-*` contidas (cópia de segurança), 77 divergentes não conferidas por conteúdo. **A issue 75 foi fechada** a pedido dele (05/12/2026), com comentário. **A branch `ccr-eb485ab2-i6bdf9` NÃO foi apagada:** o proxy da sessão recusa a escrita em refs (HTTP 403); ele autorizou apagar só essa e o ato fica com ele (script `scripts/termux_limpar_branches.sh`, E107 adendo).

## O que esta validação NÃO prova
- Não prova leitura seletiva do START nem redução do START de engenharia além dos tetos (187 KB para cerca de 109 KB nos três documentos).
- Não prova que as 77 branches divergentes são descartáveis (conteúdo não conferido).
- Os tetos medem bytes, não utilidade do texto restante.
