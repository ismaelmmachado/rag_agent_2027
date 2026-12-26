# Etapa 8 — Relatório (Observabilidade e FinOps reais)

Data: 2026-12-26 · Plano: `docs/rag-agent-2027-plano-correcao.md` (Etapa 8)

## O que mudou

1. **Métricas agregadas reais** (`app/observability/metrics.py` — novo):
   - `MetricsStore` thread-safe: `requests_total`, `cache_hits`/`cache_misses`, latências (P95 real calculado da amostra), `total_cost_usd` acumulado
   - `/query` agora registra cada requisição real (latência medida com `time.monotonic`, custo real da rodada) na store
   - `/metrics` retorna `get_metrics()` — snapshot do uso real, não mais zeros fixos
2. **Preços reais com falha alta** (`app/finops/budget.py`):
   - `MODEL_PRICES`: tabela declarada por modelo (gpt-4o-mini, gpt-4o, openrouter/free) em USD/token
   - `calculate_cost` levanta `ValueError` para modelo desconhecido — nunca custa zero silenciosamente
3. **Circuit breaker antes do LLM** (`app/api/query.py`):
   - Header `X-Session-Cost` (custo acumulado da sessão do cliente) verificado ANTES de qualquer chamada de geração
   - Acima de `SESSION_BUDGET_LIMIT` (0.05 USD) → **HTTP 429 "Cost Limit Exceeded"**, com `errors: ["cost_limit_exceeded"]` no log
4. **Monitor sobre dados reais** (`scripts/monitor.py`):
   - `coletar_metricas_recentes` lê do `metrics_store` da aplicação (P95, custo médio real, cache hit rate)
   - Sem uso registrado: zeros honestos de "sem uso", não placeholder disfarçado
   - Alertas existentes (P95 > 2x baseline, custo > 1.5x baseline) agora avaliam dados reais

## Testes (regra 3 confirmada)

Novos: `tests/test_etapa8.py` (7 testes) — **5 falhavam no código anterior** (métricas fixas em zero, custo 0 para desconhecido, 200 com orçamento estourado, monitor lendo placeholder, ImportError de get_metrics/metrics_store); **7/7 verdes** após a correção.

## Evidência (rodada real, 2026-12-26)

```
python3 -m pytest tests/test_etapa8.py -v   → 7 passed
python3 -m pytest tests/ -q                 → 69 passed, 1 skipped
python3 -m pytest tests/ --cov=app -q       → cobertura TOTAL 90% (459 stmts, 45 miss)
python3 scripts/check_readme.py             → README OK
```

Cobertura subiu de 86% → **90%** com os módulos da Etapa 8.

## Nota honesta sobre custo no caminho atual

`/query` ainda retorna a resposta stub (Etapa 3 bloqueada por LLM) — sem chamada LLM, o custo real da rodada é 0.0, e é isso que é registrado (não inventado). Quando a Etapa 3 desbloquear, o custo virá de `calculate_cost` com `MODEL_PRICES` e as métricas refletirão gastos reais sem mudança de código.

## Pendências desta etapa — nenhuma

## Próxima etapa

Etapa 9 — Decisão do reranker: medir recall@k/precision@k com e sem RerankerMLP fora do conjunto de treino; sem ganho consistente, remover (o plano exige prova ou remoção).
