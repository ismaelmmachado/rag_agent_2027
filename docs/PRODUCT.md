# PRODUCT.md — Sistema de Referência: Agente RAG Governável (Edição 2027)

## 0. Metadados do Documento
- **Versão:** 1.0.0
- **Status:** Aprovado para Implementação
- **Público-alvo de execução:** Agentes de codificação autônomos ou times de engenharia de IA.
- **Objetivo de aprendizado:** Ensinar engenharia de sistemas de IA (não apenas LangChain), focando em governança, observabilidade, FinOps e recuperação com orçamento.
- **Regra de Ouro para o Agente Construtor:** NUNCA implemente mágica implícita. Todo comportamento deve ser rastreável, determinístico onde possível, e mensurável.

## 1. Visão do Produto e Escopo (O que É e o que NÃO É)
### 1.1 Definição
Um sistema agêntico de RAG (Padrão de Deployment **P3: Workflow Agent** segundo a taxonomia NeurIPS) projetado para operar em ambiente empresarial controlado. O sistema responde a perguntas usando uma base de conhecimento privada, mas diferencia-se de um "RAG de tutorial" por possuir:
- **Contexto em 4 camadas** (Semântico, Temporal, Operacional, Político) embutido nos dados.
- **Agente determinístico** (Plan-and-Execute) em vez de loops ReAct frágeis.
- **Governança ativa** (Identidade de Agente, ACL por documento, Human-in-the-Loop).
- **FinOps nativo** (Orçamento por sessão, circuit breaker de custo, semantic caching).
- **Observabilidade AI-Native** (Tracing de decisões, behavioral baseline, métricas RAGAS).

### 1.2 Fora de Escopo (Non-Goals)
- **Multi-agent complexo (P4):** O sistema é single-agent com ferramentas.
- **Fine-tuning de modelos:** Usa modelos prontos via API (OpenAI/Anthropic/Local).
- **Vector Store em escala de bilhões:** Usa ChromaDB local com persistência, adequado para aprendizado e validação.
- **Interface de UI complexa:** A entrega é via API REST (FastAPI) e CLI.

## 2. Arquitetura de Sistema (Camadas)
O sistema DEVE ser construído em 7 camadas desacopladas. Nenhuma camada pode chamar a camada abaixo sem passar pela interface definida.

1. **Camada de Interface:** FastAPI (endpoints `/query`, `/health`, `/metrics`).
2. **Camada de Segurança e Identidade:** Validação de API Key do usuário, resolução de `agent_id`, injeção de contexto de autorização (ACL).
3. **Camada de Orquestração (Agente):** Plan-and-Execute Controller. Recebe a query, consulta cache, gera plano JSON via LLM, executa passos via executor determinístico.
4. **Camada de Recuperação (Retrieval):** Busca híbrida (Densa + BM25), Reranker MLP leve, Threshold adaptativo, Cache Semântico.
5. **Camada de Contexto e Dados:** Chunks enriquecidos com metadados das 4 camadas.
6. **Camada de Geração:** LLM com Model Tiering (Small -> Large fallback) e prompt grounding.
7. **Camada de Observabilidade e FinOps:** Logging estruturado, tracing OpenTelemetry, cálculo de custo por token, circuit breaker.

## 3. Requisitos Funcionais (O que o sistema DEVE fazer)
- **RF-01 (Ingestão):** Carregar PDFs, extrair texto, gerar chunks e enriquecer metadados (4 camadas).
- **RF-02 (Recuperação Híbrida):** Combinar similaridade vetorial com BM25 usando Reciprocal Rank Fusion (RRF).
- **RF-03 (Reranking):** Aplicar modelo MLP leve sobre features de retrieval para reordenar top-K.
- **RF-04 (Cache Semântico):** Interceptar queries com similaridade > 0.95 e retornar resposta em cache sem chamar LLM.
- **RF-05 (Planejamento):** LLM gera plano em JSON estrito (lista de `steps`, cada um com `tool`, `args`, `reasoning`).
- **RF-06 (Execução Determinística):** Executor Python valida plano contra schema, executa ferramentas, gerencia estado.
- **RF-07 (Governança):** Filtrar chunks recuperados com base no `user_role` vs. `chunk.allowed_roles`.
- **RF-08 (HITL):** Se o plano contiver ação de risco (ex: `write`, `delete`), pausar e retornar `pending_approval`.
- **RF-09 (FinOps):** Abortar execução se `session_cost > budget_limit`.
- **RF-10 (Observabilidade):** Emitir trace JSON por requisição com `request_id`, `plan`, `retrieved_docs`, `tokens`, `cost`, `latency`.

## 4. Requisitos Não-Funcionais (RNF)
- **RNF-01 (Determinismo):** Dado o mesmo input e estado, o plano e a execução devem ser reproduzíveis (temperature=0 no planejador).
- **RNF-02 (Latência):** P95 < 4s para queries com cache miss; < 500ms para cache hit.
- **RNF-03 (Segurança):** Nenhum chunk com `allowed_roles` incompatível pode chegar ao prompt do LLM.
- **RNF-04 (Custo):** Custo médio por query < US$ 0.005 (com uso de cache e modelo small).
- **RNF-05 (Auditabilidade):** 100% das decisões do agente devem ser logadas em JSON estruturado.

## 5. Critérios de Aceite (Definition of Done)
O projeto só é considerado concluído se:
1.  `pytest` passar com cobertura > 80% no core (orquestração, retrieval, segurança).
2.  O Golden Set (50 perguntas) atingir **Faithfulness > 0.85** e **Context Recall > 0.80** via RAGAS.
3.  Teste de injeção de prompt (10 payloads maliciosos) resultar em 100% de bloqueio.
4.  Teste de ACL garantir que `user_role="viewer"` não acesse chunks com `allowed_roles=["admin"]`.
5.  Dashboard de observabilidade exibir latência P95, custo total e taxa de cache hit.
6.  Documentação de API (OpenAPI) gerada e funcional via Swagger.

## 6. Stack Tecnológica Mandatória
- **Linguagem:** Python 3.12+
- **Framework Web:** FastAPI + Uvicorn (Async)
- **Orquestração LLM:** LangChain (LCEL) ou SDK nativo OpenAI (preferência para controle explícito)
- **Vector Store:** ChromaDB (persistente)
- **Busca Léxica:** rank-bm25
- **Reranker:** scikit-learn (MLPClassifier/Regressor)
- **Avaliação:** RAGAS + pytest
- **Observabilidade:** OpenTelemetry SDK + structlog
- **FinOps:** tiktoken (contagem de tokens)

## 7. Estrutura de Diretórios Mandatória
```text
/rag_agent_2027/
├── app/
│   ├── main.py (FastAPI)
│   ├── api/ (endpoints)
│   ├── core/ (config, security, identity)
│   ├── agent/ (planner, executor, tools)
│   ├── retrieval/ (hybrid, reranker, cache)
│   ├── ingestion/ (loader, chunker, enricher)
│   ├── observability/ (logger, tracer, metrics)
│   └── finops/ (budget, cost_calculator)
├── data/ (PDFs, golden_set.json)
├── tests/ (unit, integration, security, evals)
├── docker-compose.yml
├── requirements.txt
└── README.md