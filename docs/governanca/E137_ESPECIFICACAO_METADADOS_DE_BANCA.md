# E137, especificação (só texto): leitura de metadados de banca por assunto (dados FAPEC)

**Registro de engenharia e proposta, não contrato.** Decisão dele de 08/12/2026: "sim, especificar primeiro". Nenhum arquivo de contrato foi alterado; cada um só com aprovação expressa por arquivo.

## Para que serve
Hoje as estruturas do TEC (`tec_estrutura_caderno`) trazem **contagem por assunto**, mas o guia mistura bancas, anos e cargos (por exemplo o 523 reúne FAPEC e FCC, 2023 a 2026). O ranking da LG7 (`docs/pedagogia/LG7_PONTOS_DE_COBRANCA_20261208.md`) é inferência porque não há dado de banca. O que falta é saber, **por assunto, quantas questões são da FAPEC, de que ano e de que cargo**.

## Operação proposta: `tec_perfil_banca` (leitura, sem texto de questão)
- **Parâmetros (lista fechada):** `caderno_id` (mesmo formato do `tec_estrutura_caderno`), `banca` (`FAPEC`), `eixo` (`assunto` ou `ano`). Sem texto livre além do motivo.
- **Resposta (até 50 itens):** um item por assunto ou ano com `assunto | total FAPEC | total do caderno | anos`; **nunca** enunciado, alternativas, gabarito, comentário do professor, mapa, vídeo nem dado de desempenho. Passa pelos mesmos filtros do canal (`PROIBIDO_TEC`), inclusive a regra de `folha`.
- **Por que só metadados:** o texto integral de questão é vetado hoje (`PRODUCT.md`, perfis dos agentes, S10-R3/R4, S14-R8, filtro `texto_de_questao`). A DEC-FLX-7 (bloco `B9E-POLITICA-QUESTAO`, pendente) é que decidiria usar enunciado e alternativas literais; **esta operação não depende dela**.

## Arquivos que mudariam (um por vez, aprovação dele por arquivo)
1. `catalogo/` ou o catálogo de procedimentos da Zapia (`scripts/catalogo_zapia.py --check`): procedimento novo; o hook ENG fica como está.
2. `scripts/canal_engenharia.py`: entrada em `OPERACOES` e o formato dos parâmetros.
3. Testes e contraprovas: recusa de parâmetro fora da lista, de item com texto de questão e de resposta com mais de 50 itens.
4. Se o catálogo exigir, atualização do hook ENG (colagem dele, exceção já usada).

## Limites
- Não está provado que o TEC exiba banca e ano por assunto na tela que a Zapia lê; a `eng-0053` mostrou o filtro "Banca: FAPEC, FCC" e "Ano: 2023 a 2026", mas não a contagem cruzada. Uma sonda de leitura (`notebook_relatar_tela` análogo) diria se é viável **antes** de qualquer mudança de contrato.
- Mesmo com a operação, as normas da UFMS (LG7) só terão dado se existirem questões FAPEC delas; pode não haver nenhuma.
- A resposta é autorrelato da Zapia (B); conferida por código quanto à forma, não quanto ao conteúdo.
