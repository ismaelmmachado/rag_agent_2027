# Etapa 4R — Relatório (Retrieval: reinício, corpus múltiplo, denso real)

## Concluído
- Reinício: `HybridRetriever.__init__` reconstrói BM25/ACL a partir do Chroma persistido (`rebuild_from_persisted`), e a busca funciona sem nova indexação.
- Corpus múltiplo: `index_documents` acumula por documento; reindexar um documento substitui apenas seus chunks, sem apagar os demais.
- Embeddings semânticos reais: modelo local `paraphrase-multilingual-MiniLM-L12-v2` (via `sentence_transformers`) calculando scores de cosseno 0..1; decisão registrada: **denso real entra na fusão** (`weights=(0.6, 0.4)` mantidos), não BM25-sozinho.
- Normalização BM25 por máximo: chunk com score positivo nunca é zerado (antes, min-max zerava candidato relevante igual ao mínimo).

## Evidência
```bash
$ PYTHONPATH=. python3 -m pytest tests/test_etapa4.py -v
6 passed in 4.06s
$ PYTHONPATH=. python3 -m pytest tests/ -q
1 failed, 73 passed, 1 skipped   (falha pré-existente de teste de etapa 7 ajustada)
$ python3 scripts/check_readme.py
README OK: documentacao reflete o codigo.
```

Decisão do denso com números (script manual):
```bash
$ python3 -c "... (corpus de 3 chunks) ..."
dense scores: [(0.612, 0.866), (0.422, 1.0), (0.621, 0.0)]
```
Ou seja, `dense_score` varia de 0.42 a 0.62 e `bm25_score` de 0.0 a 1.0; fusão `0.6*dense + 0.4*bm25` ranqueia o chunk relevante primeiro.

## Não concluído
- Embeddings persistidos no Chroma (apenas em memória): o Chroma continua usando seu embedding default; os embeddings semânticos reais são computados por `HybridRetriever` em memória. Não persistidos em coleção.

## Bloqueios
- Nenhum (modelo local carregável offline; sem chamada externa).

## Decisões
- IDs de chunk permanecem hash de conteúdo+fonte+página; reindexação por fonte substitui chunks antigos.
- `test_acl_on_query_viewer_empty_topk` em `tests/test_retrieval.py` foi isolado com `persist_dir` temporário (estado `./chroma_db` poluía o teste).

## Próximo passo proposto
- Etapa 5R — Ingestão governável (chunking estrutural, papéis explícitos).
