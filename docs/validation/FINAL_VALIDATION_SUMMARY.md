# Resumo Final da Validação — Agente RAG Governável (Edição 2027)

> Data: 2026-12-26 · Método: plano de validação real, Fases 0–6, nenhuma métrica inventada.

## Estado verificado (evidência colada/rodada)

| Verificação | Resultado |
|---|---|
| Suíte de testes | **30 passed, 1 skipped** (skip: RAGAS real, pendente de modelo com crédito) |
| Cobertura (`pytest --cov=app`) | **85%** (alvo >80%) |
| Check de docs (`scripts/check_readme.py`) | **OK** |
| Injection blockrate | **21/21 = 100%** (10 conhecidos + 11 novos, incluindo espanhol e indirect) |
| ACL viewer × admin | ✅ Na consulta (pré top-k), no cache (roles na chave) e como pós-filtro (2ª barreira) |
| Corpus | PDF de 5 páginas → **35 chunks** com `allowed_roles` contextual (LGPD restrito a admin) |
| Golden set | **50 itens** (10/20/10/5/5, incl. 5 ACL viewer), schema validado |
| Swagger | ✅ `/docs` + `/openapi.json` (testes dedicados) |
| FinOps | ✅ `CostLimitExceeded` dispara no teste |
| Middleware | ✅ Registrado no FastAPI, `X-Request-ID` validado, 100% coberto |

## Fases do plano de validação

| Fase | Status | Evidência |
|---|---|---|
| 0 — Congelar a verdade | ✅ | `BASELINE_STUBS.md` (snapshot Fase 0; ver nota de atualização) |
| 1 — Segurança (cache-ACL, ACL-na-consulta, injection ampliado) | ✅ | `F1_CACHE_ACL_INJECTION.md`; issue #8 detectada → corrigida → fechada |
| 2 — Ingestão real | ✅ | `F2_INGESTAO.md` (pypdf direto, sem fallback) |
| 3 — Golden set honesto | ✅ | `F3_GOLDEN_SET.md` (50 itens + 5 ACL) |
| 4 — RAGAS real | ⛔ **Pendente** | `FASE4_STATUS.md` — OpenRouter free responde 200 mas `content: None` (modelo reasoning); `:free` não-reasoning testados = 404 |
| 5 — Reranker com prova | ✅ Decisão | `F5_RERANKER.md` — desligado por padrão; reavaliar com corpus ≥50 chunks |
| 6 — Cobertura e DoD | ✅ (exceto Fase 4) | `F6_DOD.md` |

## Itens da Definition of Done (PRODUCT.md §5)

1. ✅ pytest verde, cobertura >80% no core
2. ⛔ Golden Set + RAGAS reais — **pendente (Fase 4)**: precisa modelo LLM funcional
3. ✅ 100% bloqueio de injection (21/21 payloads)
4. ✅ ACL viewer não acessa chunks admin (consulta, cache e pós-filtro)
5. ⚠️ /metrics exposto e testado, mas com zeros (números reais dependem da Fase 4)
6. ✅ Swagger/OpenAPI funcional

## Caminhos para fechar a Fase 4 (decisão humana)

- **(a)** Adicionar créditos pagos no OpenRouter (ou OpenAI) e rodar `python3 tests/run_evals.py`
- **(b)** Localizar modelo `:free` não-reasoning atual no catálogo OpenRouter e ajustar `LLM_MODEL` no `.env`

Após a Fase 4: reavaliar reranker (Fase 5) com o corpus de 35 chunks e popular `/metrics` com uma rodada real.
