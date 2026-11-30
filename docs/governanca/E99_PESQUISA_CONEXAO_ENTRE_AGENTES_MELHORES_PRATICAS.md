# E99 — Pesquisa: melhores práticas e estado da arte para a conexão entre agentes (30/11/2026; PEND-01, PR #245)

**Natureza:** pesquisa de apoio ao PEND-01 (ponto de entrada dos gates). **Não é especificação nem aprovação de contrato.** Método: sete buscas na web; li os **resumos devolvidos pela busca**, não os documentos inteiros. **Não li** o texto normativo do A2A; do MCP vi só trechos. Os identificadores de arXiv de 2026 (`2609.37196`, `2611.00729`, `2606.15057`) vêm só dos resultados da busca e **não foram abertos**: tratar como não verificados. Confiança: B (fonte secundária), exceto onde dito.

## O que a literatura sustenta
1. **A autorização fica fora do modelo.** OWASP, *AI Agent Security Cheat Sheet* (https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html): aplicar a autorização no componente de execução, fora do contexto do agente; a confirmação "o usuário aprovou" não basta; a aprovação liga-se ao ator, à ferramenta e aos parâmetros normalizados, com validade e proteção contra replay; ferramenta desconhecida é negada. AgentCap (https://arxiv.org/pdf/2611.00729, não aberto): portão determinístico que emite capacidades assinadas, de curta duração, por ação, recurso, sessão e orçamento. ToolFence (https://arxiv.org/pdf/2609.37196, não aberto): plano de autorização compilado antes de ler conteúdo externo.
2. **Fluxo de controle separado do dado não confiável.** CaMeL (https://arxiv.org/abs/2503.18813): interpretador que rastreia a origem de dados e instruções e aplica políticas por capacidade; 67% das tarefas do AgentDojo com segurança provada; limitação admitida: o usuário define as políticas. Dual LLM (https://simonwillison.net/2025/Apr/11/camel/): modelo privilegiado que planeja e modelo em quarentena que lê o conteúdo; o próprio autor reconhece lacunas.
3. **Padrões de projeto** (https://arxiv.org/pdf/2506.08837): seis padrões, entre eles *action-selector* (o agente só escolhe entre chamadas predefinidas e não vê a saída das ferramentas) e *plan-then-execute* (plano fixo antes de ler dado não confiável; a injeção ainda pode adulterar argumentos). Trocam capacidade por segurança; nenhum elimina a injeção.
4. **Filtros não bastam.** *The Attacker Moves Second* (https://arxiv.org/pdf/2510.09023): das 12 defesas testadas, a maioria passou de 90% de sucesso do atacante sob ataque adaptativo. AgentDojo (https://neurips.cc/virtual/2024/poster/97522): 97 tarefas e 629 casos de segurança, com ataques fixos. Sophos (https://www.sophos.com/en-us/blog/inside-the-lethal-trifecta-blast-radius-reduction-in-ai-agent-deployments): reduzir o alcance do dano; um corretor guarda a credencial e faz a chamada.
5. **Identidade e delegação.** A2A (resumos de https://developers.redhat.com/articles/2025/08/19/how-enhance-agent2agent-security e https://docs.nvidia.com/nemo/agent-toolkit/1.8/components/auth/a2a-auth.html): Agent Card público, credenciais obtidas fora do protocolo, autorização deixada ao agente remoto, TLS e mTLS. MCP (https://modelcontextprotocol.io/specification/latest/basic/authorization): servidor como servidor de recursos OAuth, parâmetro `resource` (RFC 8707), sem repasse do token recebido (confused deputy), troca de token (RFC 8693); a revisão vigente não foi verificada.
6. **Ameaças-padrão.** OWASP Top 10 for Agentic Applications 2026 (https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications/): confirmei só três itens (sequestro de objetivo, mau uso de ferramentas, abuso de identidade e privilégio).

## Decisão do proprietário (30/11/2026) sobre o que entra no PEND-01
Entram **todas as quatro práticas**, como micro tarefas do mesmo lote, uma por vez: (1) **capacidade assinada** por ação; (2) **plano antes do dado externo** (lista de chamadas declarada antes de ler TEC, Qconcursos ou Notebook; chamada fora da lista é recusada); (3) **quarentena do conteúdo externo** (quem lê texto não confiável não tem ferramentas e devolve só dado estruturado); (4) **corretor de credencial** (o modelo nunca recebe as chaves) e **teste com atacante adaptativo** (rotulado como medida de robustez, não prova de segurança). Esta pesquisa vira o E99. Ele **aprovou ligar o módulo ao fluxo real** do Tutor/Coach; essa aprovação **não cobre** `agents/`, `AGENTS.md` nem `PRODUCT.md`, que seguem exigindo aprovação expressa para o arquivo. No E71, o PASS só vale com os quatro critérios do G5.1; o resto fica PARTIAL, sem meta numérica.

## Mapa para o desenho
| Prática | Estado hoje |
|---|---|
| Autorização determinística fora do modelo, aprovação ligada a ator, ferramenta, destino e parâmetros, com validade e nonce; fail-closed | `scripts/tool_gateway.py` (SHA pinado), testado só de forma isolada |
| Ligação do agente ao gateway | **ausente**: nenhum fluxo da `main` chama o gateway (E71) |
| Plano antes do dado externo | não implementado |
| Quarentena do conteúdo externo | não implementada (há filtros de conteúdo, que não são barreira) |
| Corretor de credencial | previsto no `AGENTS.md`, não provado em implantação |
| Avaliação adaptativa | não existe; a matriz é de casos fixos |

## Limites
Fontes secundárias e resumidas; a literatura aponta que **nenhuma** das práticas elimina a injeção de prompt. O resultado correto do PEND-01 é "o efeito externo exige capacidade válida e plano declarado", **não** "o Tutor é imune". Produtos comerciais de gateway não foram avaliados.
