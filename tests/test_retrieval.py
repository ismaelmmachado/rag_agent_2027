# Ref: EVALUATION_FINOPS.md / MRR threshold
import pytest
import tempfile
from app.ingestion.loader import load_pdf
from app.retrieval.hybrid import HybridRetriever
from app.retrieval.reranker import RerankerMLP
from app.retrieval.acl import filter_by_acl

def test_hybrid_retriever():
    # Configura chunks (do loader)
    chunks = load_pdf("data/documento_exemplo.pdf", allowed_roles=["viewer"])
    retriever = HybridRetriever(persist_dir=tempfile.mkdtemp())
    retriever.index_documents(chunks)
    # Etapa 2 do plano: user_role obrigatório (padrão negar) — busca com papel válido
    results = retriever.retrieve("documento", k=2, user_role="viewer")
    assert len(results) > 0
    # e sem papel, nega
    assert retriever.retrieve("documento", k=2, user_role=None) == []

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

def test_acl_on_query_blocks_admin_chunk():
    from app.retrieval.hybrid import HybridRetriever
    chunks = [
        {"content": "documento admin secreto", "context_political": {"allowed_roles": ["admin"]}},
        {"content": "documento publico", "context_political": {"allowed_roles": ["viewer", "admin"]}},
    ]
    retriever = HybridRetriever(persist_dir=tempfile.mkdtemp())
    retriever.index_documents(chunks)
    results = retriever.retrieve("documento", k=4, user_role="viewer")
    contents = [r["content"] for r in results]
    assert "documento admin secreto" not in contents
    assert "documento publico" in contents

def test_acl_on_query_viewer_empty_topk():
    from app.retrieval.hybrid import HybridRetriever
    chunks = [
        {"content": "admin apenas", "context_political": {"allowed_roles": ["admin"]}},
    ]
    retriever = HybridRetriever(persist_dir=tempfile.mkdtemp())
    retriever.index_documents(chunks)
    results = retriever.retrieve("admin apenas", k=4, user_role="viewer")
    assert len(results) == 0  # viewer nunca recebe chunk admin mesmo que top-k vazio
