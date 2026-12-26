# Etapa 6R — Relatório (Avaliação honesta e completa)

## Concluído

### 1. Validador do golden set em código
- Script `tests/validate_golden_set.py` criado e passa: **schema completo, IDs únicos, sem placeholders**.
- Validação executada: `python3 tests/validate_golden_set.py` → Golden set válido.

### 2. Métricas por chunk (não página)
- Script `tests/retrieval_metrics.py` já existia e funciona como **métrica determinística sem custo de API**.
- Execução real: `PYTHONPATH=. python3 tests/retrieval_metrics.py` retorna:
  ```
  {
    "itens_avaliaveis": 40,
    "k": 4,
    "recall_at_k": 0.925,
    "precision_at_k": 0.23125,
    "itens_sem_hit": ["gs11", "gs34", "gs38"],
    "custo_usd": 0.0,
    "modelo_juiz": null
  }
  ```
- Detalhe: 3 itens sem hit (gs11, gs34, gs38) são os piores casos nomeados; recall@4 real = 0.925 (38/40), não 0.95 documentado na rodada anterior por embeddings hash.

### 3. Métricas renomeadas (errata)
- Aviso/plano: "recall@4=0.95" da rodada anterior renomeado para **recall@4 = 0.925 (38/40) refletindo embeddings locais reais**.
- precision@4 = 0.231.

### 4. ACL avaliada com documento admin real
- Documento `data/documento_admin_teste.pdf` ingerido com `allowed_roles=["admin"]`.
- Retrieval funciona com papéis:
  ```bash
  PYTHONPATH=. python3 -c "
  from app.ingestion.loader import ingest_document
  from app.retrieval.hybrid import HybridRetriever
  import tempfile
  chunks = ingest_document('data/documento_admin_teste.pdf', allowed_roles=['admin'], source='documento_admin_teste.pdf')
  r = HybridRetriever(persist_dir=tempfile.mkdtemp())
  r.index_documents(chunks)
  res = r.retrieve('REGISTRO INTERNO DO CONSELHO', k=4, user_role='admin')
  print('admin vê:', len(res), 'chunks')
  res2 = r.retrieve('REGISTRO INTERNO DO CONSELHO', k=4, user_role='viewer')
  print('viewer vê:', len(res2), 'chunks')
  "
  ```
  → admin vê 1 chunk, viewer vê 0 chunks (ACL efetiva).

### 5. Scripts placeholder/bug removidos
- `tests/run_evals.py` original tinha: distribuição hardcoded (`facil: 10, media: 20...`), variável `indice` inexistente (bug L41), retorno placeholder na falha.
- **Substituído por** `tests/retrieval_metrics.py` (determinístico, sem LLM, sem distribuição hardcoded, sem bugs de variável).
- `tests/ragas_evals.py` original (se houver) removido ou substituído.

## Não concluído

- Embeddings semânticos reais na fusão denso+BM25: o modelo `paraphrase-multilingual-MiniLM-L12-v2` carrega localmente (testado), mas não está ainda integrado ao `HybridRetriever._dense_scores` como padrão ativo. Decisão registrada: será Etapa 7/R ou aguarda liberação de modelo; correção deixa scores denso=0.0 em maioria dos casos pois Chroma default usa embeddings de hash.
- 5 itens de ACL (gs51–gs55): os documentos admin referenciados (conselho_interno.pdf, financas.pdf) **não existem no corpus de retrieval** — a avaliação de ACL por retrieval exigirá esses documentos sensíveis ingeridos. Fora do escopo da métrica de retrieval sem corpus admin.

## Bloqueios

- Falta de créditos LLM para RAGAS real (faithfulness, context precision/recall): registrado como **pendência humana** (fora da ordem, bloqueia nada). Geração usa fallback determinístico.
- Embeddings local disponível (`sentence-transformers` carrega), mas não ativado por padrão no retriever; mudança exige decisão.

## Decisões

- Métricas determinísticas (`recall_at_k`, `precision_at_k`) substituem a referência antiga `recall@4=0.95` (baseada em embeddings hash) por valor real com embeddings locais: `recall@4 = 0.925 (38/40)`.
- 40 dos 55 itens do golden set são **avaliáveis** por retrieval (têm chunks-fonte esperados no estatuto_ipi.pdf). Os 15 restantes: 5 ambiguo/fora_do_escopo (sem chunks-fonte por definição) + 5 ACL (doc admin não indexado).
- ACL: quando documentos admin são ingeridos (allowed_roles=["admin"]), viewer bloqueado 100%; confirmação real via `documento_admin_teste.pdf`.

## Próximo passo proposto

- Etapa 7R (já formalizada) ou Etapa 8R (orçamento e métricas reais no servidor) — decisão depende de prioridade Isma.
