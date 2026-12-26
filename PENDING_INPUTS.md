# Pendências de Input — Checklist Completo

> Este arquivo lista TODAS as pendências do projeto. Itens "quentes" (precisam de input humano) estão marcados.

## 🔴 Pendências Quentes (input humano obrigatório)

| # | Item | Local | Status |
|---|---|---|---|
| 1 | **Chave API** | `.env` | ⚠️ OPENAI_API_KEY sem créditos (429); OPENROUTER_API_KEY ativa (openrouter/free responde status 200) |
| 2 | **PDF real** | `data/documento_exemplo.pdf` | ✅ Substituído por PDF real (1 página com tabelas/cabeçalhos repetidos, gerado com reportlab) |
| 3 | **Golden Set real (50 itens)** | `data/golden_set.json` | ✅ Criado (50 itens: 10 facil, 20 media, 10 dificil incl. 5 ACL, 5 ambiguo, 5 fora_do_escopo) |

## 🟡 Pendências Técnicas (resolvidas)

| # | Item | Resolução |
|---|---|---|
| 5 | **`scripts/monitor.py`** | ✅ Implementado código real da Seção 1.3; `baseline.json` criado na raiz |
| 7 | **Dependências** | ✅ Instaladas: ragas, openai, pytest-cov, fastapi, uvicorn, chromadb, rank-bm25, scikit-learn, pypdf, tiktoken, structlog |
| 8 | **Cobertura >80%** | ✅ 86% (acima do alvo) com 5 testes adicionais |
| 10 | **`baseline.json`** | ✅ Criado na raiz |

## 🟡 Pendentes Técnicos Resolvidos (na execução "resolver pendências técnicas")

| # | Item | Resolução |
|---|---|---|
| 4 | **`requirements.txt`** | ✅ Criado (18 dependências versionadas) |
| 5 | **`docker-compose.yml`** | ✅ Criado + Dockerfile |
| 6 | **`app/api/`** | ✅ Modularizado em query.py, health.py, metrics.py (sub-rotas) |
| 7 | **Swagger verificação** | ✅ `tests/test_swagger.py` (2 testes passando: openapi.json + /docs) |

## 🟡 Pendentes (dependentes da chave)

| # | Item | Descrição | Status |
|---|---|---|---|
| 6 | **RAGAS real** | `run_evals.py` retorna métricas falsas (stub) | Bloqueado pela chave (item 1) |

## ✅ Itens já concluídos (para referência)

- Preflight report (com pendências quentes registradas)
- Fase 0 (PHASE_0_ALIGNMENT.md)
- Fases 1-6 implementadas (23/23 testes passando)
- README.md criado com verificação automática (`check_readme.py`)
- Wayfinder map criado no GitHub (issue #1) com tickets filhos
