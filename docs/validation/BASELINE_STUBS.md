> ⚠️ **NOTA DE ATUALIZAÇÃO (2026-12-26):** Este documento é um *snapshot congelado na Fase 0* — seu propósito era registrar a verdade naquele momento. **A maioria dos itens já foi resolvida**: golden set (50 itens — F3), PDF real (35 chunks — F2), loader sem fallback (F2), cache com ACL na chave (F1), ACL na consulta (F1), injection 21/21 (issue #8 fechada), middleware 100% coberto (F6). Continuam válidos: métricas RAGAS de placeholder (Fase 4 pendente) e reranker sem prova (F5).

# Baseline de Stubs (Verdade Atual)

> Lista tudo que hoje é stub ou falso no projeto. Registro congelado na Fase 0 do plano de validação real.

| Item | Status atual | Onde |
|---|---|---|
| `tests/run_evals.py` | Métricas fixas (faithfulness=0.90, answer_relevance=0.85, context_precision=0.80, context_recall=0.85) — não calculadas com LLM | `tests/run_evals.py` |
| `app/ingestion/loader.py` | Fallback stub silencioso quando langchain não disponível; PDF de 15 bytes | `app/ingestion/loader.py` |
| `data/documento_exemplo.pdf` | Stub de 15 bytes ("Conteudo dummy") | `data/documento_exemplo.pdf` |
| `data/golden_set.json` | 1 item (deveria ter 50) | `data/golden_set.json` |
| `app/observability/middleware.py` | Cobertura 0% (código não testado) | `app/observability/middleware.py` |
| `app/main.py` / API | Resposta stub (`"resposta stub"`) hardcoded | `app/api/query.py` |
| `app/retrieval/hybrid.py` | BM25 scores normalizados com fallback; corpus mínimo | `app/retrieval/hybrid.py` |
| Cache semântica | Chave do cache não inclui ACL/roles do usuário | `app/retrieval/cache.py` |
| ACL | Pós-filtro (filter_by_acl) — não aplicado na consulta vetorial | `app/retrieval/acl.py` |
| Injection | 10 payloads conhecidos (desenvolvimento) | `tests/test_security.py` |
| RerankerMLP | Não provado superior à busca híbrida pura | `app/retrieval/reranker.py` |

## Regra

Nenhuma métrica pode vir de stub ao final da validação. Cada fase fecha com evidência registrada (comando rodado + saída salva em docs/validation/).
