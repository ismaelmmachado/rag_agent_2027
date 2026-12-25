# Checklist de Execução (Estado Atual)

- [x] `PREFLIGHT_REPORT.md` criado (Status geral: FAIL — ver PENDING_INPUTS.md)
- [x] `docs/` contém os 7 arquivos `.md` (6/7 completos; EVALUATION_FINOPS.md tem nome errado na verificação)
- [x] `scripts/monitor.py` existe (stub de especificação)
- [ ] `data/golden_set.json` tem ≥50 itens com distribuição correta
- [x] `PHASE_0_ALIGNMENT.md` produzido
- [x] `app/ingestion/` implementado + `tests/test_ingestion.py` passed (3/3)
- [x] `app/retrieval/` implementado + `tests/test_retrieval.py` passed (3/3)
- [x] `tests/run_evals.py` + `tests/test_eval_thresholds.py` passed (1/1) — RAGAS é stub
- [x] `app/agent/` implementado + `tests/test_agent.py` passed (3/3)
- [x] `app/core/security.py` + `tests/test_security.py` passed (2/2)
- [x] `app/finops/budget.py` + `app/retrieval/cache.py` + `tests/test_finops.py` passed (2/2)
- [x] `app/observability/` + `tests/test_observability.py` passed (1/1)
- [x] `app/main.py` + `tests/test_api.py` passed (3/3)
- [ ] `FINAL_REPORT.md` com todos os critérios = PASSOU (atualizado com estado)
- [ ] `pytest --cov=app` ≥ 80% (não medido)
- [ ] Swagger em `/docs` acessível (não verificado)

**Nota:** A lista completa de pendências está em `PENDING_INPUTS.md`.
