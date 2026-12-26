# Etapa 4 — Relatório (Retrieval correto)

Data: 2026-12-26 · Plano: `docs/rag-agent-2027-plano-correcao.md` (Etapa 4)

## O que mudou (`app/retrieval/hybrid.py` — reescrito)

1. **Fusão denso+BM25 real**: `_dense_scores` (Chroma, distância→score 0..1) + `_bm25_scores` (normalizado 0..1), combinados pelos pesos declarados `weights=(0.6, 0.4)` — o denso deixou de ser "consultado e descartado". Cada resultado expõe `dense_score` e `bm25_score`.
2. **ACL sem fome de top-k**: filtro por papel aplicado **por candidato** sobre `CANDIDATE_EXPANSION = 5×k` candidatos — se os primeiros k são admin, o viewer ainda recebe os seus k.
3. **IDs estáveis com proveniência**: `chunk_id = sha256(fonte|página|conteúdo)[:16]`; cada chunk carrega `source` e `page_number` (citação rastreável).
4. **Reindexação idempotente**: `upsert` por chunk_id — reindexar 2x não duplica (212→212 no teste de carga inicial; 5→5 nos testes isolados); estado reconstruído após reinício via `PersistentClient`.

## Testes (regra 3 do plano confirmada)

Novos: `tests/test_etapa4.py` (6 testes). **Antes da correção: 4 failed / 2 passed; depois: 6/6 verdes.**
Os 2 que "passavam" antes passavam por coincidência (ranking semântico acidental + persistência residual), não por cumprimento do contrato.

## Evidência (rodada real, 2026-12-26)

```
python3 -m pytest tests/test_etapa4.py -v   → 6 passed
python3 -m pytest tests/ -q                 → 44 passed, 1 skipped
```

## Verificação no corpus real (Estatuto da IPI, 203 chunks)

Amostra de perguntas retornam resultados com citação `[src, página, dense, bm25]`. Honestamente: `dense_score=0.00` na maioria dos casos — o Chroma default usa embeddings de hash, não semânticos de verdade. A fusão está correta e usa os dois sinais; a qualidade semântica real requer embeddings de modelo (registrado como pendência da Etapa 5/6).

## Pendências desta etapa

- Embeddings semânticos reais (requer modelo de embedding — mesmo bloqueio de LLM da Etapa 3, ou modelo local)
- Chunking por estrutura (Etapa 5) deve reduzir a fragmentação de artigos que degrada o ranking

## Próxima etapa

Etapa 5 — Ingestão governável (chunking por estrutura, allowed_roles explícito por documento, contextos reais).
