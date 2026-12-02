# E103 — AUD-01: folga do START do WORKFLOW sem subir o limite (lote B6-HIGIENE-BOOTSTRAP, PR #254)

**Natureza:** entrega de engenharia, 01/12/2026, por decisão dele ("arquivar sem subir o limite do START"). Registro, não contrato.

## O problema
`state/WORKFLOW.json` estava em 62.454 bytes: **~1,1 KB** abaixo do guard de folga do E92 (63.536) e ~3 KB do limite de 64 KiB do START. Qualquer item novo na fila quebrava o teste e a abertura de lote.

## O que foi feito (conteúdo preservado)
1. **Formato canônico (`scripts/workflow_format.py`):** cada item de `work_queue` passa a ocupar **uma linha**; o restante segue com `indent=2`. É só formatação: `json.loads` devolve o **mesmo objeto**, com as mesmas chaves e a mesma ordem (testado contra o formato antigo). **62.454 → 52.265 bytes (−10,2 KB; folga de ~11 KB sob o limite)**. `record_merge_receipt.py` passou a gravar por esse módulo, senão o próximo recibo traria o arquivo de volta ao tamanho antigo (testado: o recibo grava no formato canônico).
2. **Arquivo das prioridades feitas:** `ato`, `destrava` e `nota` de P1 a P10 (17 campos maiores que 80 caracteres) foram encurtados com a marca ` … [arq-20261201]`; o texto integral está em `ARQUIVO_PRIORIDADES_WORKFLOW_20261201.md` (seção `### <id>#<campo>`). Leitura nos testes por `tests/fila_helper.py::prioridade_integral`.
3. **Teste de folga (`tests/test_workflow_format.py`):** o arquivo real precisa estar no formato canônico e **12 KB abaixo** de 64 KiB; o limite do START **não subiu** (E92 intacto).

## Limites
O formato canônico só protege se todo escritor do WORKFLOW usar `workflow_format.dumps`; edição à mão em formato antigo ainda funciona (o teste de formato a acusa). O guard do E92 (63.536) segue valendo e agora tem ~11 KB de folga. Os itens planejados seguem a regra: só entram na fila com folga medida por teste.
