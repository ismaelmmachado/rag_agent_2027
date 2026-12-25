# Fase 6 — Cobertura e DoD final

Data: 2026-12-25

## Cobertura

- **92%** (acima do alvo >80%) — middleware.py agora 100% (registrado em app/main.py + teste test_middleware.py)
- 30 testes passando, 1 skip (thresholds RAGAS — bloqueado pela chave)

## Checklist DoD (item a item)

| Critério | Status | Evidência |
|---|---|---|
| pytest verde | ✅ 30 passed | comando rodado |
| cobertura >80% | ✅ 92% | pytest --cov=app |
| faithfulness >0.85 real | ⛔ bloqueado (chave) | Fase 4 pendente |
| context recall >0.80 real | ⛔ bloqueado (chave) | Fase 4 pendente |
| injection 100% | ⚠️ 10/10 conhecidos; novos 9/11 (81.82%) | issue #8 |
| ACL viewer×admin | ✅ incluindo cache | testes Fase 1 |
| /metrics números reais | ⚠️ stub (zeros) | dados reais pendentes |
| Swagger acessível | ✅ test_swagger.py | 2 testes passando |
| FinOps CostLimitExceeded | ✅ teste | test_finops.py |

## Itens não atingidos (sem maquiagem)

1. RAGAS real (chave OpenAI) — bloqueado
2. /metrics com números reais de uma rodada (depende de RAGAS/LLM real)
3. Taxa 100% injection nos 11 novos (issue #8 aberta)
