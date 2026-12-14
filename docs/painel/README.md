# Painel de estudo (cópia de referência, v11)

Arquivo único `PAINEL_ESTUDO_v11.html`: painel pessoal de acompanhamento do plano v2.5b do cargo 324, para uso no celular (mobile-first) e em tablet e computador. Funciona abrindo o arquivo no navegador, sem servidor nem biblioteca externa.

**Arquitetura (Foco + Agenda + Workspace).**
- Celular: cartão "Próxima atividade" com Iniciar, Concluir e registro rápido de Acerto e Erro com Desfazer; agenda do dia por período (manhã e tarde) com progresso; rodapé fixo com Hoje, Revisões, Desempenho e Plano.
- Abas simplificadas: cada aba mostra o essencial e guarda o resto em "Ver mais" (fechado por padrão).
- Telas largas: a partir de 900 px, menu lateral; a partir de 1280 px, painel de indicadores à direita.

**Cores (referência do aplicativo do proprietário):** azul-marinho `#011E48`, verde `#02CB01` e branco. Toda superfície verde (botões, abas, selos, contador, tiles verdes, cartão concluído, dia concluído no calendário) tem letras e ícones brancos em negrito; caixas de seleção são sempre redondas (regra de garantia no fim do CSS; pedido do proprietário; contraste 2,2:1, abaixo do mínimo WCAG, mitigado com sombra fina azul-marinho nas letras); azul-marinho com letras brancas para navegação e controle.

**Persistência (inalterada em relação ao v10):** `localStorage` na chave `painel-estudo-v2` (formato `{state, cfg}`), chave antiga `painel-estudo-v1` migrada, cronômetro em `painel-estudo-v2-t` e, quando o runtime do artefato existe, o banco com os documentos `dias/AAAA-MM-DD` e `config/painel`. Backup para copiar e restaurar na aba Plano.

**O que esta cópia NÃO traz, de propósito:** a marca da UFMS (o manual de identidade visual exige análise e aprovação da Agecom para uso) e o nome do estudante (o repositório é público). No lugar ficam o texto "UFMS" e o título "Painel de estudo". A versão publicada como artefato privado usa a marca em versão monocromática.

**Dados:** o plano está embutido no arquivo (copiado de `docs/pedagogia/PLANO_V2_5B_UFMS_20261214.md`, com os nomes por extenso). Nenhum resultado individual entra aqui. O que o estudante marca fica no navegador ou no banco do artefato, nunca neste repositório.

**Testes feitos antes do registro (Playwright, navegador de teste, celular simulado):** funcionais (39), acessibilidade automática, compatibilidade com dados do v10, banco simulado e teclado (43), varredura de botões, 34 dias e 221 tarefas (44), abas simplificadas (21) e letras brancas nas superfícies verdes. Também HTML validado sem erros. Não testado: Android real nem sincronia real entre dois aparelhos. Os roteiros de teste não estão versionados.

**Não é registro oficial de desempenho.** A flag `personal_results_writes_enabled` continua falsa.

**Ligação com o Coach e o Tutor (14/12/2026).** O painel grava, no banco privado do artefato (nunca neste repositório), o documento `resumo/atual`: por dia, tarefas feitas e do plano, minutos do plano e reais, questões feitas e acertos e exceções marcadas; acerto por matéria; assuntos de erro que se repetem; revisões atrasadas. As rotinas de notificação (Coach 05:41, Tutor 14:43 e o resumo de domingo às 19:07) só leem esse documento. Nas notificações o desempenho aparece só de forma qualitativa (sem números, humor nem texto do recado), porque a tela bloqueada é visível. O campo "Recado para o Coach e o Tutor" usa as exceções e a nota do dia. O alerta de atraso (dois dias de estudo abaixo da metade do plano) é do Coach e propõe ajuste, sem cobrar horas; a decisão é do estudante.

**Ajustes do plano pelo Coach e pelo Tutor (14/12/2026, autorizados pelo estudante).** A rotina diária das 20:13 (fuso de Campo Grande, até 15/01/2027) pode gravar no máximo 2 documentos na coleção `ajustes` do banco privado do artefato. O painel lê essa coleção, aplica o ajuste e mostra o cartão "Plano ajustado" com o botão Desfazer (ajuste desfeito não é reaplicado). Tipos aceitos: `redirecionar` (ênfase de matéria na prática mista), `reduzir` (prática mais curta, mínimo 10 min), `acrescentar` e `mover` (prática, só com espaço no dia). **Limites impostos no código do painel, mesmo que uma rotina erre:** só dias futuros; nunca simulados e minissimulados (02/01, 09/01, 12 a 15/01) nem domingos de descanso; nunca revisões do ciclo S21, blocos novos nem datas; teto de 240 min por dia. O plano v2.5b deste repositório não é alterado pelas rotinas (elas não têm acesso ao GitHub); a consolidação dos ajustes no plano versionado é feita em sessão de engenharia, só com a mudança de agenda e sem desempenho nem identificação do estudante.

**Aba Arquivos (S1 do plano `.specs/features/painel-anexos`, 14/12/2026).** O estudante escolhe um CSV (até 10 MB), o dia (ou "geral") e o agente (Coach, Tutor ou os dois). Os dados do anexo vão para `anexos/<id>` e o conteúdo para `corpos/<id>` (CSV até 150 KB em linha; maior vai para o armazenamento de arquivos do artefato). A lista mostra "Aguardando leitura" até a rotina marcar `lidoPor`. Excluir pede segundo toque. Nada vai ao GitHub. Excel e PDF chegam nas próximas fatias. Testes: `node tests/painel/anexos_s1.js` (exige `playwright`).

**Matéria em destaque (14/12/2026).** Nas tarefas (cartão de foco e agenda) aparece só a matéria; o assunto fica oculto e abre ao tocar na matéria (seta). O texto das telas é justificado. Testes: `node tests/painel/assuntos.js`.
