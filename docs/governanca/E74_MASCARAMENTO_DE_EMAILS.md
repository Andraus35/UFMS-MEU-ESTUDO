# E74: e-mails pessoais fora dos documentos do repositório público (item PP-14), 30/11/2026

**Natureza:** entrega do item `PP-14` (achados A5 e A10 de `AUDITORIA_HERANCA_20261129.md` e `AUDITORIA_FIM_DE_SESSAO_20261129.md`; gate G4.1 do bloco 4). **Decisão do proprietário (29/11/2026): mascarar só o decorativo.** Os textos funcionais colados na Zapia **ficam**, numa lista FECHADA de exceções (mascará-los exigiria nova colagem na Zapia, ato dele). Não toca `agents/`, `AGENTS.md`, `PRODUCT.md` nem `.claude/`.

## O que havia (antes)
Duas contas de Gmail do proprietário (a do Notebook, `a***@gmail.com`, e a do Gmail da engenharia, `s***@gmail.com`) apareciam inteiras em **38 ocorrências em 17 arquivos** versionados de um repositório **público**: narrativa de documentos (decorativo) e texto funcional (hooks, rotina, prompts, código que os gera, testes que os travam).

## O que mudou
| Peça | Comportamento |
|---|---|
| Mascaramento | 18 ocorrências decorativas em 7 arquivos passaram para a forma `primeira letra + *** + @domínio` (`CAPACIDADES_ZAPIA_VERIFICADAS`, `E46` (exceto o texto de teste colado), `E47`, `E48_N1_RODADA_4_PREPARO`, `E49` (exceto o texto do hook), `E52` e `tests/test_capacidades_zapia.py`). Nada foi apagado; só o endereço inteiro. |
| `scripts/email_gate.py --check` | Varre os arquivos **versionados** (`git ls-files`); reprova todo endereço de **provedor de consumo** (gmail, hotmail, outlook, yahoo, icloud, proton e similares) fora da lista; institucionais (`ufms.br`, `fapec.org`), de sistema (`notifications@github.com`) e de exemplo (`example.com`) não contam; endereço mascarado não casa. A saída mostra o endereço **mascarado**, nunca inteiro. Código 0 ok, 2 reprova. |
| `config/emails_excecoes.json` | **Lista FECHADA** com 12 arquivos, cada um com **máximo** de ocorrências e **motivo**: textos funcionais colados na Zapia (`config/rotina_instrucoes.json`, o texto do hook em E49, o teste manual em E46, o roteiro Termux), o código que gera hooks (`scripts/canal_engenharia.py`, `canal_n1x.py`, `canal_pergunta.py`, `notebook_gates.py`, `termux/diag_salvar.sh`) e os testes que travam esses textos (`test_canal_engenharia`, `test_canal_n1x`, `test_e41_hook_notebook`). Um endereço a mais num arquivo da lista **reprova**; exceção **obsoleta** (arquivo sem e-mail) **reprova**: a lista só pode encolher. |

## Testes (`tests/test_email_gate.py`, com contraprova)
E-mail decorativo reprova e a saída não vaza o endereço; outros provedores reprovam; maiúsculas contam; institucional, de sistema, de exemplo e mascarado não contam; arquivo não UTF-8 e arquivo fora do git são ignorados; exceção com máximo passa, **um a mais reprova**, sem motivo reprova, obsoleta reprova, outro arquivo não herda a exceção; configuração ausente reprova; CLI com códigos 0 e 2; **o repositório real passa** (e tem exceções, então o teste não passa por estar vazio), a lista tem 12 arquivos e os decorativos mascarados não voltam por ela. Os endereços de teste são montados em tempo de execução: o próprio teste não cria ocorrência literal.

## Para tirar um arquivo da lista
Mascare o texto, **atualize o hook na Zapia** (nova colagem, ato dele) e remova a entrada de `config/emails_excecoes.json`; o gate cobra a remoção quando o endereço some.

## Limites (honestos)
- O endereço **já esteve** público: o mascaramento não o apaga do **histórico do git** nem de clones, forks e caches; só impede novas ocorrências decorativas. Reescrever o histórico é decisão dele e **não** foi feito (nem proposto: reescrita é destrutiva e não vale o ganho).
- A detecção cobre **domínios de consumo conhecidos**; um provedor fora da lista passa. Não detecta nome, telefone, CPF ou o e-mail escrito por extenso (`fulano arroba gmail`).
- As **exceções funcionais continuam públicas**: é o custo aceito da decisão dele de 29/11/2026.
- Rodar o gate depende de `git ls-files`; sem o git, ele percorre a árvore (inclui arquivos ignorados).
