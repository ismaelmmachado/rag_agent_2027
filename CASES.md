# Casos de Aplicação Prática

> Exemplos de aplicação do projeto `rag_agent_2027` em cenários reais.

---

## Caso 1: Consulta jurídica corporativa (já detalhado em `README.md`)

**Entrada:** `POST /query {"question": "Qual o prazo de contestação de um contrato com cláusula de foro?"}`

**Pipeline:** security → cache → plan-and-execute → retrieval híbrido + ACL → reranker → LLM → observability/finops.

**Resultado:** resposta fundamentada nos contratos, com trace completo. ACL restringe acessos por papel.

---

## Caso 2: Finanças corporativas (detecção de fraudes)

**Entrada:** `"Quais vendas acima de R$ 10.000 tiveram desconto anormal?"`

**Pipeline:**  
- Perfil do usuário (role: analista de fraudes) → ACL restringe a dados de faturamento  
- Retrieval híbrido (transações + produtos) com reranking  
- Resposta com transações suspeitas + trace de custo  
- Se o sistema detectar uma ação de risco (ex.: "revertar venda"), a query para com `PENDING_HITL` — aprovação humana.

---

## Caso 3: Recursos Humanos (triagem de candidaturas)

**Entrada:** `"Qual o prazo para resposta a uma oferta?"`

**Pipeline:**  
- ACL: candidatos só veem vagas que permitem (role: candidato)  
- Pergunta comum → cache hit (resposta estável, custo zero)  
- Pergunta sobre benefícios → HITL se a resposta for jurídica.

---

## Caso 4: Documentação técnica (onboarding de novo funcionário)

**Entrada:** `"Como funcionam os acessos de dados sensíveis?"`

**Pipeline:**  
- Busca na wiki interna (PDFs)  
- Enriquecimento com 4 contextos (temporal, operacional, político)  
- Resposta grounded, com custo controlado por sessão  
- Se a pergunta exigir decisão de RH → HITL.

---

## Caso 5: Viagens da empresa (política de viagem)

**Entrada:** `"Posso viajar para o exterior?"`

**Pipeline:**  
- Políticas internas indexadas (PDFs)  
- ACL por papel (quem pode viagens; quanto gastaria)  
- Se envolver custo acima do orçamento da sessão → abort → `CostLimitExceeded` (FinOps)  
- Se envolver ação de risco (ex.: "cancelar voo") → HITL.

---

## Ver também

- `README.md` — visão geral do projeto, arquitetura, endpoints, testes
- `PENDING_INPUTS.md` — pendências de input
- `IMPROVEMENTS.md` — melhorias planejadas
