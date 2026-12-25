# rag_agent_2027 — Sistema de Referência: Agente RAG Governável (Edição 2027)

> **Status:** Piloto em desenvolvimento — 25/25 testes passando, cobertura 86%. **Métricas de qualidade ainda não medidas com dados reais** (ver `docs/validation/BASELINE_STUBS.md`).
> **Pendências documentadas em [`PENDING_INPUTS.md`](PENDING_INPUTS.md)** e no [mapa de wayfinding #1](https://github.com/ismaelmmachado/rag_agent_2027/issues/1).

Um sistema agêntico de RAG (**P3: Workflow Agent**, taxonomia NeurIPS) para ambiente empresarial controlado. Responde a perguntas sobre uma base de conhecimento privada, diferenciando-se de um "RAG de tutorial" por:

- **Contexto em 4 camadas** (Semântico, Temporal, Operacional, Político) embutido nos dados
- **Agente determinístico** (Plan-and-Execute) — sem loops ReAct frágeis
- **Governança ativa** (Identidade de Agente, ACL por documento, Human-in-the-Loop)
- **FinOps nativo** (Orçamento por sessão, circuit breaker, semantic caching)
- **Observabilidade AI-Native** (Tracing de decisões, behavioral baseline, métricas RAGAS)

---

## Arquitetura (7 camadas)

```text
Interface (FastAPI) → Segurança/Identidade → Orquestração (Plan-and-Execute)
    → Recuperação (Híbrida + Reranker + Cache) → Contexto/Dados (4 camadas)
    → Geração (LLM + Model Tiering) → Observabilidade/FinOps
```

Fluxo de dados (`POST /query`):

```text
Cliente → Security (validar identidade) → Observability (request_id) → FinOps (budget)
    → Cache Semântico (hit: resposta em cache, cost=0)
    → miss: Planner (LLM gera plano JSON) → Executor (steps determinísticos)
        → Retrieval (híbrido + ACL + rerank MLP) → LLM (resposta)
    → FinOps (calcular custo) → Observability (trace JSON) → Resposta
```

## Estrutura do Projeto

```text
rag_agent_2027/
├── app/                  # Código-fonte (7 camadas)
│   ├── main.py           # FastAPI: /query /health /metrics
│   ├── core/             # security.py (sanitize_query, resolve_identity, apply_acl)
│   ├── agent/            # planner.py executor.py tools.py
│   ├── retrieval/        # hybrid.py reranker.py cache.py acl.py
│   ├── ingestion/        # loader.py enricher.py
│   ├── observability/    # logger.py middleware.py
│   └── finops/           # budget.py
├── data/                 # PDFs + golden_set.json (stubs atuais)
├── tests/                # 9 arquivos de teste
├── docs/                 # Especificações (PRODUCT, ARCHITECTURE, DATA_MODEL, ...)
├── scripts/monitor.py    # Monitoramento de baseline
├── baseline.json         # Baseline comportamental
└── .scratch/             # Issue tracker local (fallback)
```

## Endpoints (FastAPI)

| Método | Rota | Descrição |
|---|---|---|
| POST | `/query` | Executa pipeline completo `{question, user_token} → {answer, trace}` |
| GET | `/health` | `{status: "ok"}` |
| GET | `/metrics` | `{p95_latency_ms, total_cost_usd, cache_hit_rate, requests_total}` |

Documentação Swagger em `/docs` (FastAPI gerada automaticamente).

## Instalação e Execução

```bash
# Dependências (Python 3.12+)
pip install -r requirements.txt

# Rodar testes
pytest tests/

# Cobertura
pytest --cov=app --cov-report=term-missing

# Servidor
uvicorn app.main:app --reload
```

## Verificações Automatizadas

Existe um script `scripts/check_readme.py` que verifica se o README reflete o código real:
- Endpoints declarados no README existem em `app/main.py`
- Arquivos mencionados no README existem
- Testes mencionados no README existem

Para rodar: `python3 scripts/check_readme.py`

## Testes (23/23 passando, cobertura 86%)

| Arquivo | Cobertura |
|---|---|
| `tests/test_ingestion.py` | Ingestão de PDF, enriquecimento 4 contextos |
| `tests/test_retrieval.py` | Híbrido, reranker MLP, ACL viewer/admin |
| `tests/test_agent.py` | Rejeição tool desconhecida, PENDING_HITL, depends_on inválido |
| `tests/test_security.py` | 10 payloads injection bloqueados, query normal permite |
| `tests/test_finops.py` | Budget excedido levanta CostLimitExceeded, cache hit/miss |
| `tests/test_observability.py` | Log JSON contém request_id, plan, stats |
| `tests/test_api.py` | /query 200/400, /health 200 |
| `tests/test_eval_thresholds.py` | Thresholds RAGAS (stub) |
| `tests/test_coverage.py` | Testes complementares de cobertura |

## Pendências (Inputs Quentes)

Consulte [`PENDING_INPUTS.md`](PENDING_INPUTS.md) — itens que precisam de input humano:
`OPENAI_API_KEY`, PDF real (`data/documento_exemplo.pdf`), golden set real com 50 itens (`data/golden_set.json`), RAGAS real.

## Deployment para Comunidade

Para implantar em uma igreja comunitária, veja [`DEPLOYMENT_CHURCH.md`](DEPLOYMENT_CHURCH.md).

## Casos de Aplicação

Veja [`CASES.md`](CASES.md) para exemplos práticos de aplicação.

## Melhorias Propostas

Veja [`IMPROVEMENTS.md`](IMPROVEMENTS.md) para as 3 melhorias planejadas:
1. Modularizar API + `requirements.txt` + `docker-compose.yml`
2. RAGAS reais + Golden Set 50 itens
3. Monitor funcional + verificação do Swagger

## Regras de Governança do Projeto

1. **Determinismo**: planner temperature=0, executor determinístico — proibido `create_react_agent`/loops ReAct (`AGENT_SPEC.md`)
2. **ACL**: nenhum chunk incompatível chega ao prompt do LLM (`SECURITY_GOVERNANCE.md`)
3. **FinOps**: `SESSION_BUDGET_LIMIT = 0.05 USD`; abortar com `429 Cost Limit Exceeded`
4. **Auditabilidade**: 100% das decisões logadas em JSON estruturado (`OBSERVABILITY.md`)
5. **Rastreabilidade**: cada arquivo criado carrega comentário `# Ref: <doc> / <requisito>`

## Licença

Este projeto é um sistema de referência educacional — edição 2027.
