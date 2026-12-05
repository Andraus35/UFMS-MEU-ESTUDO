# Arquivo de `memory/PENDENCIAS_ABERTAS.md`, branches conferidas e decisões (05/12/2026)

**Texto movido sem alteração pelo lote AUD-02 (adendo de 05/12/2026). Histórico, não estado vigente; o resultado está em `E107` e `E130`.**

**Branches conferidas por conteúdo (05/12/2026, PR #266; E107 adendo):** das 77 divergentes, 59 têm PR mesclado e nenhum arquivo ausente na `main` (só histórico de squash), `ccr-e2-emenda-s5-s4` perdeu arquivos de propósito no #149 (registro de leitura do TEC; não ressuscitar) e `ccr-eb485ab2-i6bdf9` está contida na `main`: **61 a apagar com tag de arquivo antes** (`docs/governanca/E107_LISTA_BRANCHES_A_APAGAR.txt`, `scripts/termux_limpar_branches.sh`; simulação por padrão; roda com o token dele, o proxy recusa refs). **Mantidas:** `ccr-9699853e-b5gizp` (PR #94 fechado sem merge: base de conhecimento das plataformas, único trabalho nunca mesclado; decisão dele), `claude/ufms-meu-estudo-rm09-o778z5` e as 44 `archive/`. Substitui o comando de apagar só uma branch descrito acima.

**Decisões dele sobre as branches (05/12/2026, perguntas automatizadas):** ele roda `cd /home/user/UFMS-MEU-ESTUDO && bash scripts/termux_limpar_branches.sh` (simulação) e depois com `--apagar`, e me avisa para eu conferir por leitura; `ccr-9699853e-b5gizp` (PR #94) fica mantida como arquivo; as 44 `archive/` ficam por ora.
