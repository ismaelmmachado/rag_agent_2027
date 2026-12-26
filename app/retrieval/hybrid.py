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
        self.bm25_roles = []  # sets de allowed_roles por chunk
        self.bm25 = None

    def index_documents(self, chunks: list[dict]):
        ids = [f"chunk_{i}" for i in range(len(chunks))]
        docs = [c["content"] for c in chunks]
        for i, c in enumerate(chunks):
            allowed = c.get("context_political", {}).get("allowed_roles", [])
            if isinstance(allowed, str):
                allowed = [a for a in allowed.split(",") if a]
            self.bm25_roles.append(set(allowed))
        # Metadados com allowed_roles como lista
        metadatas = []
        for i in range(len(chunks)):
            metadatas.append({"idx": i, "allowed_roles": list(self.bm25_roles[i])})
        self.collection.add(ids=ids, documents=docs, metadatas=metadatas)
        self.bm25_corpus = docs
        self.bm25 = BM25Okapi([d.split() for d in docs])

    def _filter_by_role(self, chunks: list[dict], user_role: str) -> list[dict]:
        # Filtro de ACL no cliente: mantém apenas chunks cujo allowed_roles inclui o papel
        return [c for c in chunks if user_role in c.get("context_political", {}).get("allowed_roles", [])]

    def retrieve(self, query: str, k: int = 4, user_role: str = None) -> list[dict]:
        # Padrão NEGAR: sem user_role, nenhuma busca é executada (Etapa 2)
        if user_role is None:
            return []

        # Busca sem filtro primeiro para obter candidatos
        # (filtro aplicado abaixo, de forma determinística)
        # 1. Recuperar top resultados totais
        dense_results = self.collection.query(query_texts=[query], n_results=k)
        dense_ids = dense_results["ids"][0][:k] if dense_results["ids"] else []
        tokenized_query = query.split()
        bm25_scores = self.bm25.get_scores(tokenized_query) if self.bm25 else []
        top_bm25 = sorted(range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True)[:k]

        # 2. Filtrar por ACL (user_role) ANTES de retornar top-k
        # 3. Combinar, priorizando os que passaram no filtro
        combined = []
        seen = set()
        for rank in top_bm25:
            doc = self.bm25_corpus[rank]
            if user_role is not None and user_role not in (self.bm25_roles[rank] if rank < len(self.bm25_roles) else set()):
                continue
            if doc in seen:
                continue
            seen.add(doc)
            score = bm25_scores[rank] / (max(bm25_scores) + 1e-9) if len(bm25_scores) else 0
            combined.append({"content": doc, "score": score, "idx": rank})
            if len(combined) >= k:
                break
        return combined[:k]
