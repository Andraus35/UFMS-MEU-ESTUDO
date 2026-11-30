# E76: proteções do repositório conferidas no GitHub (item PP-16), 30/11/2026

**Natureza:** entrega do item `PP-16` (gate G4.3 do bloco 4). A fila marcava o item como **bloqueado** por "acesso do proprietário às configurações do repositório". **A leitura mostrou que esse bloqueio não vale para a leitura:** o token desta sessão alcança, só em leitura, a proteção da `main`, as configurações de segurança, os rulesets e os erros do CODEOWNERS (`gh api` REST). O que o token **não** alcança, e o que é **decisão** dele, fica abaixo, sem ser declarado como verificado.

## Leitura de 30/11/2026 (`E76_LEITURA_20261130.json`, gerada por `python scripts/protecoes_repo.py --ler`)
| Proteção | Lido | Veredito |
|---|---|---|
| `main` protegida, PR obrigatório | sim | ok |
| Check obrigatório `validate` com ramo atualizado (strict) | sim | ok |
| Force push e exclusão da `main` | desligados | ok |
| Regras valem para administradores (`enforce_admins`) | sim | ok |
| Conversas resolvidas antes do merge | sim | ok |
| Revisões obsoletas descartadas | sim | ok |
| Secret scanning e **push protection** | ligados | ok |
| CODEOWNERS sem erro de sintaxe no GitHub; cobre `AGENTS.md`, `PRODUCT.md`, `agents/`, `.claude/`, `.github/` | sim | ok |
| Rulesets | 0 | informativo |

## Lacunas (decisão dele; listadas, **não** corrigidas por mim)
1. **A revisão de Code Owners NÃO é exigida** (`require_code_owner_reviews` falso): o CODEOWNERS existe e é válido, mas **não vale como exigência**: qualquer mudança em `AGENTS.md`, `agents/`, `.claude/` ou `.github/` passa só com o check `validate`. O cabeçalho do próprio CODEOWNERS já dizia que isso é ato dele. **Inferência, não testada:** com um único mantenedor, o autor do PR não aprova o próprio PR e as regras valem para administradores; ligar a exigência sem um bypass pode travar o merge dele. É um risco real a decidir, não uma recomendação de ligar.
2. **Nenhuma aprovação de PR é exigida** (0): a proteção real é o check e a conversa resolvida, não revisão humana.
3. **Dependabot de segurança desligado** (secret scanning ligado). Nada foi alterado.

## Não verificado (o token ou o proxy não alcançam)
- Permissões e aprovações de **GitHub Actions** (o endpoint devolve 403 pelo proxy desta sessão) e a política de PR de fork: **não lidas**; só ele vê em Settings.
- Se a assinatura de commits é exigida (a leitura devolveu o campo vazio): **não afirmado**.
- Que a ordem das regras está como ele quer: a leitura diz **o que está ligado hoje**, não **por que**.

## Entrega de código
`scripts/protecoes_repo.py`: `--ler` (só leitura, `gh api` GET; imprime o instantâneo só com os campos da política) e `--check` (offline; política mínima reprova, lacunas listam). `tests/test_protecoes_repo.py` (contraprova de cada regra, lacunas que somem quando ele liga, CODEOWNERS sem `/.claude/` reprova, `--ler` com respostas simuladas e sem vazar campo fora da política, o fonte não contém método de escrita, CLI com códigos 0, 1 e 2). **Releitura:** rode `python scripts/protecoes_repo.py --ler` com `gh` autenticado e compare com o instantâneo; o `--check` do arquivo gravado vale **na data lida**, não para sempre (nenhuma CI relê o GitHub).

## Limites
- É leitura de **configuração** (confiança A: veio da API do GitHub), não prova de que as proteções barram um ataque; nada foi testado empurrando para a `main`.
- Quem tem acesso de administrador pode mudar tudo isto depois; este documento não monitora.

## Releitura depois do ato dele em Settings (30/11/2026, 16:44Z; `E76_LEITURA_20261130_APOS_SETTINGS.json`)
Ele rodou, no Termux, o `ligar_protecoes.sh` (dry-run primeiro, depois `--aplicar`, com backup local). A releitura pelo token da sessão mostra:
- **Dependabot de segurança: `enabled`** (era `disabled`).
- **Ruleset `codeowners-main` (id 28408796), `active`, na branch padrão:** regra `pull_request` com **`require_code_owner_review: true`** e 0 aprovações; **bypass** do papel Admin (`RepositoryRole:5`) no modo **`pull_request`**. A proteção clássica da `main` continua com `revisao_code_owners_exigida` falso: a exigência vive agora no ruleset (por isso o leitor passou a ler `rulesets_detalhe`).
- Restou **uma lacuna** (decisão dele): nenhuma aprovação de PR é exigida (0). As outras duas (Code Owners e Dependabot) estão **fechadas**.

**Não testado:** que o bypass deixa ele mesclar o próprio PR pelo site, e que o **token da sessão do Claude** consegue mesclar PRs que tocam arquivos de contrato (`AGENTS.md`, `PRODUCT.md`, `agents/`, `.claude/`, `.github/`); isso só aparece no primeiro merge de um desses PRs (o #243 toca `.claude/`). A API devolveu também `require_extra_approval_for_unattributed_changes: true` (padrão do GitHub), cujo efeito sobre commits do Claude **não foi avaliado**. O endpoint `automated-security-fixes` é bloqueado pelo proxy desta sessão; o `enabled` do Dependabot vem de `security_and_analysis` do repositório.

## Primeiro caso real do ruleset (30/11/2026, 21:51Z)
O PR #243 (que toca `.claude/`) foi mesclado pelo **token da sessão** (squash, `082a60ce0a18a99744ad727a9a110dc5544c6e46`, `sha` do head exigido na chamada, CI da `main` verde, run 142209952496) **sem bloqueio** pelo ruleset `codeowners-main`, com o PR fora de draft e 0 aprovações. **Não provado:** por que passou (bypass do papel do token, ou o ruleset não alcançar este token) e se `require_extra_approval_for_unattributed_changes` teria efeito; isto é **um caso**, não prova de que arquivos de contrato estejam protegidos contra este token.
