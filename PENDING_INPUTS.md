# Pendências de Input — Checklist Completo

> Este arquivo lista TODAS as pendências do projeto. Itens "quentes" (precisam de input humano) estão marcados.

## 🔴 Pendências Quentes (input humano obrigatório)

| # | Item | Local | Status |
|---|---|---|---|
| 1 | **Chave `OPENAI_API_KEY`** | `.env` | ❌ Faltando |
| 2 | **PDF real** | `data/documento_exemplo.pdf` | ❌ Stub (15 bytes) |
| 3 | **Golden Set real (50 itens)** | `data/golden_set.json` | ❌ Stub (1 item) — precisa: 10 facil, 20 media, 10 dificil, 5 ambiguo, 5 fora_do_escopo |

## 🟡 Pendências Técnicas (podem ser resolvidas por mim, mas requerem decisão)

| # | Item | Descrição | Sugestão |
|---|---|---|---|
| 5 | **`scripts/monitor.py`** | Stub de especificação; falta o código Python da Seção 1.3 | Posso implementar |
| 6 | **RAGAS real** | `run_evals.py` retorna métricas falsas (stub) | Pendente da chave de API |
| 7 | **Dependências** | `ragas`+`openai` instalados; demais ok | Feito |
| 8 | **Cobertura > 80%** | Não medida | Posso rodar `pytest --cov` se instalar `pytest-cov` |
| 9 | **Swagger** | Endpoints criados, mas não verificado em servidor | Posso testar |
| 10 | **`baseline.json`** | Faltando na raiz (esperado por OBSERVABILITY.md) | Posso criar stub |

## ✅ Itens já concluídos (para referência)

- Estrutura de pastas mínima (docs/ ok)
- 7 documentos de especificação (6/7 completos)
- Preflight report (FAIL por pendências quentes)
- Fase 0 (PHASE_0_ALIGNMENT.md)
- Fases 1-6 implementadas (18 testes passando)
