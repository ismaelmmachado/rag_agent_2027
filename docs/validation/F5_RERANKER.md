# Fase 5 — Reranker com prova ou remoção

Data: 2026-12-25

## Medição (recall@4, sem reranker)

- Corpus atual: 1 chunk (PDF real de 1 página)
- 10 queries do golden set → 100% retornaram ao menos 1 chunk (recall trivialmente 100% com corpus de 1 chunk)

## Decisão

**RerankerMLP desligado por padrão.** Com corpus de 1 chunk, a comparação com/sem reranker é trivial e não constitui prova. Regra (plano): "peça sem prova não fica em sistema de referência" — o reranker permanece implementado (`app/retrieval/reranker.py`) mas não faz parte do pipeline até que a medição com corpus real (após Fase 4, com dados reais) mostre superioridade consistente sobre a busca híbrida pura.

## Reavaliar quando

Corpus >= 50 chunks (golden set real + PDFs reais da comunidade) → medir recall@k e precision@k nos dois cenários e registrar decisão com números.
