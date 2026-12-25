# Ref: ARCHITECTURE.md / RF-02
# Ref: EVALUATION_FINOPS.md
import chromadb
from rank_bm25 import BM25Okapi

class HybridRetriever:
    def __init__(self, weights=(0.6, 0.4), persist_dir="./chroma_db"):
        self.weights = weights
        self.client = chromadb.PersistentClient(path=persist_dir)
        try:
            self.collection = self.client.get_collection("docs")
        except Exception:
            self.collection = self.client.create_collection("docs")
        self.bm25_corpus = []
        self.bm25 = None

    def index_documents(self, chunks: list[dict]):
        ids = [f"chunk_{i}" for i in range(len(chunks))]
        docs = [c["content"] for c in chunks]
        self.collection.add(
            ids=ids,
            documents=docs,
            metadatas=[{"idx": i} for i in range(len(chunks))],
        )
        self.bm25_corpus = docs
        self.bm25 = BM25Okapi([d.split() for d in docs])

    def retrieve(self, query: str, k: int = 4) -> list[dict]:
        # Denso via chroma
        dense_results = self.collection.query(query_texts=[query], n_results=k)
        dense_ids = [r for r in dense_results["ids"][0]] if dense_results["ids"] else []

        # Esparso via BM25
        tokenized_query = query.split()
        bm25_scores = self.bm25.get_scores(tokenized_query) if self.bm25 else []
        top_bm25 = sorted(range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True)[:k]

        combined = []
        dense_map = {doc_id: i for i, doc_id in enumerate(dense_ids)}
        for rank in top_bm25:
            doc = self.bm25_corpus[rank]
            score = bm25_scores[rank] / (max(bm25_scores) + 1e-9) if len(bm25_scores) else 0
            combined.append({"content": doc, "score": score, "idx": rank})

        return combined[:k]
