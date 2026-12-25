# Ref: EVALUATION_FINOPS.md / MRR threshold
import pytest
from app.ingestion.loader import load_pdf
from app.retrieval.hybrid import HybridRetriever
from app.retrieval.reranker import RerankerMLP
from app.retrieval.acl import filter_by_acl

def test_hybrid_retriever():
    # Configura chunks (do loader)
    chunks = load_pdf("data/documento_exemplo.pdf")
    retriever = HybridRetriever()
    retriever.index_documents(chunks)
    results = retriever.retrieve("dummy", k=2)
    assert len(results) > 0

def test_reranker_fit_predict():
    # Testa RerankerMLP
    model = RerankerMLP()
    X = [[1,2],[3,4],[5,6]]
    y = [0.5, 0.7, 0.9]
    model.fit(X, y)
    pred = model.predict([[1,2]])
    assert len(pred) > 0

def test_acl_viewer_blocks_admin():
    docs = [
        {"content": "d1", "context_political": {"allowed_roles": ["admin"]}},
        {"content": "d2", "context_political": {"allowed_roles": ["viewer"]}},
    ]
    filtered = filter_by_acl(docs, "viewer")
    assert len(filtered) == 1
    assert filtered[0]["content"] == "d2"
