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
