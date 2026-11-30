# Arquivo dos títulos completos da fila do WORKFLOW (30/11/2026, segundo lote, PR #243)

**Natureza:** arquivo **sem alteração de texto**. Os títulos abaixo foram encurtados em `state/WORKFLOW.json` (itens **já feitos**, com a entrega existente) para devolver folga ao limite de 64 KiB do START (`state/WORKFLOW.json` estava com 63.241 bytes). A marca ` … [arq-20261130b]` no fim do título encurtado aponta para este arquivo; o texto integral de cada item está na seção do seu id. **Os testes que fixavam trechos desses títulos passam a ler o texto integral por `tests/fila_helper.py::titulo_integral`** (decisão do proprietário de 30/11/2026), e `tests/test_arquivo_titulos_20261130b.py` confere o arquivo.

## Títulos da `work_queue`

### E1

Emenda do PRODUCT.md (D-18, D-02 e a decisão do OPEN-10: Notebook só pela Zapia, com a correção do D-12), com redução de bytes do documento e registro da aprovação do desenho da S6 e da ordem da S9; exige pedido de merge explícito do proprietário

### E2

Emenda da S5, da S4-R2, da S9-R1 e da S4 ao que o proprietário decidiu (D-25: sessões do app Claude na nuvem, a Zapia entrega na fila e o fluxo de Actions grava; D-26: Notebook só pela Zapia; 18/11/2026: o desempenho do TEC vem pela Zapia, pedido pelo Tutor ou pelo Coach, no lugar da exportação manual); o PRODUCT.md não muda aqui; exige pedido de merge explícito do proprietário; a Zapia não interpreta o conteúdo e relata o procedimento de extração

### E3

Operação nova, compartilhada pelo Tutor e pelo Coach (como enviar_mensagem), para pedir à Zapia o relatório de desempenho (nome, parâmetros, destino e limites no esquema de comandos e nos perfis de agents/ e de ZAPIA), em PR dedicado com texto para o proprietário aprovar; exige aprovação explícita dele para mexer em agents/; limite do pedido: no máximo 1 por dia e só com atividade concluída (decisão de 18/11/2026)

### L2

Conversor offline da tabela estruturada de desempenho entregue pela Zapia (S9-R6, R7): contrato de entrega com as colunas do apêndice do relatório (código, profundidade, título, questões, acertos, erros, peso) mais recorte, pontuação declarada pelo Tutor e data; recusa o que fugir do contrato; recalcula o derivado; arquivo bruto e valores reais nunca no repositório; sem convenção de contagem presumida; o contrato inclui o bloco `procedimento` (relato descritivo de como a Zapia extraiu o relatório: telas, passos, filtros, hora, avisos, conferências), que é autorrelato: o harness confere a forma e não o prova

### S22

Tarefas agendadas do Claude Code como gatilho dos agentes (S15-R3 a), a abrir e especificar (pedido de 25/11/2026); a entrega no minuto a TEC, Gemini e estudante segue pela Zapia; escopo na nota do HANDOFF; S21 reservada ao ciclo de revisão do E25

### HOOK2

Hook Stop de entrega final versionado em .claude/hooks/entrega_final.py e registrado em .claude/settings.json, ativo até 20/11/2026: ao fim de rodada com entrega confere git limpo e enviado, gates e suíte de testes, bloqueia o fim da rodada se algo estiver vermelho, mostra a contagem regressiva e os desbloqueios pendentes do proprietário; só lê e avisa, falha aberta; código e testes já preparados (22 de 22 mutações mortas, execução real de 66 s), a entrar em PR próprio
