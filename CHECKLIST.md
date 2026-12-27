# Checklist de Execução (Estado Atual)

> Atualizado em 2026-12-26 — reflete o estado real verificado (30 passed, 1 skipped; cobertura 86%).

## Execução ORCHESTRATION_PI_DEV.md

- [x] `PREFLIGHT_REPORT.md` criado (Status geral: FAIL — pendências documentadas; originais resolvidas ao longo do projeto)
- [x] `docs/` contém os 7 arquivos `.md` (strings obrigatórias completadas — verificação 7/7 OK)
- [x] `scripts/monitor.py` implementado com código real da Seção 1.3 (+ `baseline.json`)
- [x] `data/golden_set.json` tem ≥50 itens com distribuição correta (10/20/10/5/5, incl. 5 ACL viewer)
- [x] `PHASE_0_ALIGNMENT.md` produzido
- [x] `app/ingestion/` implementado + `tests/test_ingestion.py` passed
- [x] `app/retrieval/` implementado + `tests/test_retrieval.py` passed (5 testes: híbrido, reranker, ACL pós-filtro, ACL na consulta ×2)
- [x] `tests/run_evals.py` existe (valida chave + golden set; retorna placeholder honesto sem métricas reais) + `tests/test_eval_thresholds.py` (skip com erro claro)
- [x] `app/agent/` implementado + `tests/test_agent.py` passed (Plan-and-Execute; sem create_react_agent)
- [x] `app/core/security.py` + `tests/test_security.py` passed (10/10 conhecidos; novos 9/11 — issue #8 aberta)
- [x] `app/finops/budget.py` + `app/retrieval/cache.py` (ACL na chave) + `tests/test_finops.py` passed
- [x] `app/observability/` (logger + middleware registrado no FastAPI) + `tests/test_observability.py` + `tests/test_middleware.py` passed
- [x] `app/main.py` (modularizado em `app/api/`) + `tests/test_api.py` passed
- [x] Swagger em `/docs` verificado (`tests/test_swagger.py`: openapi.json + /docs)
- [x] `pytest --cov=app` — 86% (≥80% alvo)

## Plano de Validação Real (docs/validation/)

- [x] Fase 0 — Baseline de stubs congelado (`BASELINE_STUBS.md`)
- [x] Fase 1 — Cache-ACL, ACL-na-consulta, injection ampliado (`F1_CACHE_ACL_INJECTION.md`; issue #8)
- [x] Fase 2 — PDF real sintético + loader pypdf sem fallback (`F2_INGESTAO.md`)
- [x] Fase 3 — Golden set honesto 50 itens (`F3_GOLDEN_SET.md`)
- [ ] Fase 4 — RAGAS real — **pendente**: OPENROUTER_API_KEY ativa (status 200) mas modelo free retorna `content: None`; métricas reais exigem créditos pagos + corpus maior (`FASE4_STATUS.md`)
- [x] Fase 5 — Reranker desligado por padrão sem prova (`F5_RERANKER.md`; reavaliar com corpus ≥50 chunks)
- [x] Fase 6 — Cobertura 92%→86% pós-refactor; DoD checklist com itens bloqueados nomeados (`F6_DOD.md`)

## Plano de correção (docs/rag-agent-2027-plano-correcao.md) — progresso

- [x] Etapa 1 — Verdade documental e limpeza (`ETAPA1_RELATORIO.md`)
- [x] Etapa 2 — Identidade e autorização reais, padrão negar (`ETAPA2_RELATORIO.md`)
- [x] Etapa 3 — Fatia vertical /query — Concluída (commit 966affa; E2E 5/5; sem LLM, fallback determinístico)
- [x] Etapa 7R — Segurança no caminho real (blacklist auxiliar, prompt estruturado, injection indireta, mascaramento) (`ETAPA7R_RELATORIO.md`)
- [x] Etapa 4R — Retrieval: reinício com busca, corpus múltiplo, denso opcional declarado (ressalvas em andamento, ver adendo no relatório) (`ETAPA4R_RELATORIO.md`)
- [x] Etapa 5 — Ingestão governável: chunking estrutural, papéis explícitos (`ETAPA5_RELATORIO.md`)
- [x] Etapa 6R — Golden set real (55 itens), métricas por chunk recall@4=0,575, ACL gs51–gs55 sem vazamento, recusas fora de escopo 5/5 e ambíguos 1/5, ambiente de medição fixado e declarado (BM25 + gerador determinístico) (`ETAPA6R_RELATORIO.md`); RAGAS real pendente de LLM
- [x] Etapa 7 — Segurança em profundidade: prompt estruturado, injection indireta, mascaramento (`ETAPA7_RELATORIO.md`)
- [x] Etapa 8 — Observabilidade e FinOps reais: métricas agregadas, preços com falha alta, circuit breaker 429, monitor real (`ETAPA8_RELATORIO.md`)
- [x] Etapa 8R — Orçamento no servidor (header ignorado, 429 antes da geração), preço genérico removido, classe de sensibilidade por chunk com rota/provedor no log e `cost_by_data_class` em `/metrics`; suíte 105 passed, 1 skipped, cobertura 86,64% (`ETAPA8R_RELATORIO.md`)
- [x] Etapa 9R — Decisão do reranker: medido com/sem (recall@4 0,65 contra 0,60 no teste, latência ~16x) e removido com `scikit-learn` órfão, por falta de fonte de rótulos fora do golden set (`ETAPA9R_RELATORIO.md`)
- [ ] Etapa 10 — Instalação limpa e CI — pendente

**Rodada de referência 2026-12-26 (pós-Etapa 8):** 69 passed, 1 skipped · cobertura 90% · README check OK

## Infra e Docs

- [x] `requirements.txt` (18 dependências versionadas)
- [x] `docker-compose.yml` + `Dockerfile`
- [x] `app/api/` modularizado (query, health, metrics)
- [x] `README.md` + `scripts/check_readme.py` (check OK)
- [x] `AGENTS.md` (issue tracker, triage labels, manutenção README, domain docs)
- [x] `GLOSSARY.md` + `docs/adr/` (contexto único)
- [x] `CASES.md` (5 casos de aplicação)
- [x] `IMPROVEMENTS.md` (3 melhorias planejadas)
- [x] `DEPLOYMENT_CHURCH.md` (guia de implantação para comunidade)
- [x] `.env.example` (OpenAI + OpenRouter)
- [x] Wayfinder map no GitHub (issue #1) com tickets filhos

## Pendências restantes (sem maquiagem)

1. **RAGAS real** — modelo free responde (200) mas `content: None`; precisa de créditos pagos ou modelo free não-reasoning + corpus maior
2. **Issue #8** — payloads em espanhol não bloqueados por `sanitize_query` (2/11 novos)
3. **Corpus maior** — PDF atual tem 1 chunk; limita métricas RAGAS e a reavaliação do reranker
4. **Rodada real de métricas em produção** — `/metrics` agrega valores reais da rodada (Etapa 8R); falta rodada em produção, input humano

## Etapa 10R — Instalação limpa e CI (concluída, issue #18)

- [x] requirements.txt enxuto e declarado direto (fastapi, uvicorn, chromadb, rank-bm25, pypdf, tiktoken, structlog, pydantic, pytest, pytest-cov, httpx, python-dotenv, requests, reportlab; `openrouter` e `app/llm_config.py` mortos removidos na 10R)
- [x] .dockerignore impedindo .env na imagem
- [x] docker-compose volumes alinhados (/app/data, /app/chroma_db)
- [x] CI GitHub Actions (instalação limpa, testes, cobertura ≥80%, check README)

**Critério de aceite (10R):** clone limpo seguindo só o README sobe a API e responde `/query` autenticado sem 401 surpresa; `.env.example`/Compose com as variáveis do código. Evidência: `docs/validation/ETAPA10R_RELATORIO.md`.
