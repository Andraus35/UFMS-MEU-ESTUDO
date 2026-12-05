# E101 — PEND-01: o que o #245 entrega e o que falta para ligar (01/12/2026)

**Natureza:** relatório de entrega parcial. **O PEND-01 NÃO está concluído**: a entrega dele (`E91_PONTO_DE_ENTRADA_DOS_GATES.md`) só nasce quando o `main()` do runner chamar o ponto de entrada e os documentos de contrato forem atualizados. Este PR (#245) entrega a **biblioteca, o formato do plano, a costura opcional e o roteiro**; nada está ligado e o E71 segue em 0 PASS.

## O que existe (e foi testado)
| Peça | Arquivo | Prova |
|---|---|---|
| Ponto de entrada: plano declarado, capacidade assinada, gates reais compostos, coletor de zero efeito | `scripts/gates_entrada.py` | `tests/test_gates_entrada.py` (44 testes, 30 mutantes mortos) |
| Formato fechado do plano (chaves, operações, destinos, recibo do START) e leitor | `scripts/plano_declarado.py` | `tests/test_plano_declarado.py` (16 testes, 12 mutantes mortos) |
| Costura opcional no runner e ligação com plano irmão | `scripts/command_box_runner.py`, `scripts/entrada_ligacao.py` | `tests/test_entrada_ligacao.py` (17) e `tests/test_command_box_runner.py` (34; o E101 dizia 33, corrigido em 05/12/2026 conforme o E102); 13 mutantes mortos |
| Roteiro do ato dele no `entrada` | `docs/governanca/E100_ROTEIRO_ACAO_ENTRADA_PEND01.md` | documento |
| Pesquisa de melhores práticas | `docs/governanca/E99_PESQUISA_CONEXAO_ENTRE_AGENTES_MELHORES_PRATICAS.md` | fontes secundárias |

## Achados da composição (corrigidos)
`agendar_rotina` estava no esquema, na caixa e nos perfis, mas não na tabela da entrega (`delivery_gate`), que a recusava; o resumo do runner dizia PROMOVER quando o gate falhava por erro transitório; a revalidação dentro do ponto de entrada rejeitava tudo por `NONCE_REPETIDO` (ledger real consumido duas vezes); o ponto de entrada declarava efeito externo num reenvio idempotente.

## O que falta para ligar (lote próprio, depois do merge do #245)
1. **Horário (decisão dele de 01/12/2026): primeira observação do runner**, não a data do commit (a do commit git pode ser antedatada). O runner passa a gravar o instante em que viu o plano e o comando (em `comandos/ledger/`), e o plano só vale se foi visto em execução **anterior** à da primeira observação do comando. **Não implementado.**
2. **Ato dele:** gerar e cadastrar as duas chaves do Corretor como segredo da ação do `entrada` e aplicar a mudança da ação (roteiro E100).
3. Ligar o `main()` (ler as chaves, montar leitura, horário e contexto de entrega, passar `gate_entrada` ao `executar`), com testes do `main()` e do fluxo ponta a ponta contra o GitHub falso.
4. **Documentos de contrato** (`AGENTS.md`, `PRODUCT.md`, `agents/*.md`): aprovados por ele para alteração, **só depois de ligar e testar**, com o texto exato no PR.
5. Ressalvas do E71 que dependem da ligação (C1, C4, C17, C24) e a reavaliação da matriz (o guard vai disparar).

## Limites
O plano prova ordem 'antes do comando', não 'antes da leitura externa'; texto falso não declarado como alegação estruturada atravessa; a 'aprovação' do Corretor é a do plano, não humana por mensagem; o gateway da ligação tem ledger em memória por execução (a repetição entre execuções é do ledger durável do runner); a chave de parada `private_flow_promotion_enabled` continua falsa; a Zapia executa fora do nosso alcance.
