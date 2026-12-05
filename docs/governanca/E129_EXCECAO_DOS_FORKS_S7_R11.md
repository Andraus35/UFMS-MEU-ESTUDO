# E129 — Exceção dos forks na S7-R11 (repositório de dados em conta pessoal), 05/12/2026

**Registro de engenharia, não contrato.** Lote FORKS-S7-R11 (PR #265). Emenda aprovada por ele (opção b) com a condição "sem colaboradores", **confirmada por ele em 05/12/2026** ("só eu e o app Claude"); aprovação expressa do arquivo `docs/especificacoes/S7_PERSISTENCIA_ESCRITOR.md` no mesmo dia.

## Fatos
- Tentativa de `PATCH allow_forking=false` no `ufms-meu-estudo-dados`: o proxy da sessão recusou (403); a tentativa dele pelo Termux devolveu **HTTP 422** ("Allow forks setting can only be changed on org-owned private repositories"). A configuração **não existe em conta pessoal**.
- A S7-R11 exigia "forks desabilitados" como pré-condição para **propor** a habilitação da flag.

## O que mudou
- S7-R11: a pré-condição dos forks pode ser cumprida pela **exceção registrada** (privado, sem colaboradores nem convites além do proprietário e do app Claude, sem forks existentes), **conferida por leitura** em `scripts/piloto_preflight.py` (`forks_count`, `colaboradores`, `convites`). Com colaborador, convite ou fork a exceção cai. Teste de contrato com contraprova em `tests/test_spec_s7.py`.

## O que NÃO mudou nem foi provado
- A flag `personal_results_writes_enabled` **continua falsa**; resultados individuais seguem bloqueados.
- O ajuste `allow_forking` **não** é conferido (o campo não está no preflight); a exceção depende de **colaboradores e convites** lidos e da confirmação dele, que é autorrelato.
- As demais pré-condições da S7-R11 (P1 a P9, OPEN-01 e OPEN-02, token, prova real conferida por ele, revogação testada) **seguem pendentes**.
