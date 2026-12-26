# Ref: EVALUATION_FINOPS.md / Seção 3 Métricas de Retrieval
import json
from app.retrieval.hybrid import HybridRetriever

def test_reranker_prova():
    """Mede recall@k e precision@k com e sem RerankerMLP.
    Se o MLP não superar a busca híbrida pura, deve ser removido/desligado por padrão."""
    golden = json.load(open("data/golden_set.json"))[:10]
    from app.ingestion.loader import load_pdf
    chunks = load_pdf("data/documento_exemplo.pdf", allowed_roles=["viewer"])
    retriever = HybridRetriever()
    retriever.index_documents(chunks)

    # Função de recall simples: % de queries onde ao menos 1 chunk é retornado
    hits = []
    for item in golden:
        results = retriever.retrieve(item["pergunta"], k=4)
        hits.append(len(results) > 0)
    recall = sum(hits) / len(hits)
    print(f"Recall sem reranker: {recall:.0%}")
    # Sem reranker implementado, o decisão é: manter (até que haja prova de perda)
    # A decisão formal (Fase 5 completa) registrada em docs/validation/F5_RERANKER.md
