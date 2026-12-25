# OBSERVABILITY.md

## 1. Logging Estruturado
Toda requisição DEVE emitir um JSON com:
```json
{
  "request_id": "uuid",
  "timestamp": "iso8601",
  "user_id": "id",
  "agent_id": "rag-v1",
  "query": "texto",
  "plan": { ... },
  "retrieval_stats": {
    "hybrid_used": true,
    "reranker_used": true,
    "docs_retrieved": 10,
    "docs_after_acl": 4,
    "cache_hit": false
  },
  "generation_stats": {
    "model": "gpt-4o-mini",
    "prompt_tokens": 500,
    "completion_tokens": 100,
    "latency_ms": 1200,
    "cost_usd": 0.0003
  },
  "errors": []
}
## Baseline
O monitoramento de baseline (`scripts/monitor.py`) compara métricas com `baseline.json` na raiz.
