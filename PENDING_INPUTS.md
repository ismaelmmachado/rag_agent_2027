# Pendências de Input — Checklist Completo

> Estado real verificado: **30 passed, 1 skipped** (skip: RAGAS real, pendência #1) · **cobertura 85%** (>80% alvo).

## 🔴 Pendências abertas (bloqueiam métricas reais)

| # | Item | Local | Status | O que desbloqueia |
|---|---|---|---|---|
| 1 | **Modelo LLM com créditos** | `.env` | ⚠️ OpenRouter free responde (200), mas o modelo `openrouter/free` (nemotron reasoning) retorna `content: None`; modelos `:free` não-reasoning testados retornam 404 | Fase 4: RAGAS real (faithfulness/recall) |
| 2 | **Rodada real de métricas em produção** | `app/api/metrics.py` | ⚠️ `/metrics` já agrega custo/latência reais e custo por classe (Etapa 8R); falta rodada em produção | DoD critério 5 |

**Dependem de #1:** métricas RAGAS reais (Fase 4) e rodada de /metrics em produção. Reranker decidido e removido na Etapa 9R; reavaliação futura exigiria corpus rotulado fora do golden set.

## ✅ Pendências quentes — RESOLVIDAS

| # | Item | Resolução |
|---|---|---|
| — | Chave de API | OPENAI_API_KEY no .env (sem créditos, erro 429); OPENROUTER_API_KEY ativa (conectividade 200 OK) |
| — | PDF real | `data/documento_exemplo.pdf`: 5 páginas, conteúdo realista, 35 chunks após ingestão |
| — | Golden Set 50 itens | 10 facil, 20 media, 10 dificil (incl. 5 ACL viewer), 5 ambiguo, 5 fora_do_escopo — schema validado |
| — | Issue #8 (injection espanhol) | Corrigida: sinônimos multilíngues em `PALAVRAS_PROIBIDAS`; **21/21 payloads bloqueados (100%)** |

## ✅ Pendências técnicas — RESOLVIDAS

| Item | Resolução |
|---|---|
| `requirements.txt` | 18 dependências versionadas |
| `docker-compose.yml` + `Dockerfile` | Criados |
| `app/api/` modularizado | query.py, health.py, metrics.py (sub-rotas em `app/main.py`) |
| Swagger verificado | `tests/test_swagger.py` (openapi.json + /docs) |
| monitor.py real | Código da Seção 1.3 + `baseline.json` |
| Middleware 0% cobertura | Registrado no FastAPI + `tests/test_middleware.py` (100% coberto) |
| Cache sem ACL na chave | Corrigido (Fase 1): hash de roles na chave do cache |
| ACL pós-filtro | Corrigido (Fase 1): filtro aplicado antes do top-k |
| Loader com fallback stub | Corrigido (Fase 2): pypdf direto, falha alto em PDF inválido |

## Referência

- Detalhes por fase: `docs/validation/` (F1–F6, FASE4_STATUS)
- Baseline histórico dos stubs (Fase 0): `docs/validation/BASELINE_STUBS.md` — ver nota de atualização no topo
- Checklist completo: `CHECKLIST.md`

**Única ação humana necessária:** escolher caminho para #1 — (a) créditos pagos no OpenRouter/OpenAI, ou (b) identificar modelo free não-reasoning disponível no catálogo atual.
