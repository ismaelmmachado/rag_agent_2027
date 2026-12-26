# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 4
# Ref: ARCHITECTURE.md / RF-02
# Ref: EVALUATION_FINOPS.md
import hashlib
import chromadb
from rank_bm25 import BM25Okapi

# Fator de expansão de candidatos: busca 5x mais candidatos que k
# antes de aplicar ACL, para evitar "fome de top-k" (Etapa 4)
CANDIDATE_EXPANSION = 5


def _chunk_id(content: str, source: str, page_number) -> str:
    """ID estável de chunk: hash de conteúdo + fonte + página."""
    raw = f"{source}|{page_number}|{content}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


class HybridRetriever:
    def __init__(self, weights=(0.6, 0.4), persist_dir="./chroma_db"):
        self.weights = weights  # (denso, esparso) — usados de fato na fusão
        self.client = chromadb.PersistentClient(path=persist_dir)
        try:
            self.collection = self.client.get_collection("docs")
        except Exception:
            self.collection = self.client.create_collection("docs")
        self.bm25_corpus = []
        self.bm25_roles = []  # sets de allowed_roles por chunk
        self.bm25 = None

    def index_documents(self, chunks: list[dict]):
        """Indexa chunks com ID estável (idempotente: reindexar sobrescreve)."""
        ids, docs, metadatas = [], [], []
        seen_ids = set()
        for c in chunks:
            source = c.get("source", "unknown")
            page = c.get("page_number", 0)
            content = c["content"]
            cid = _chunk_id(content, source, page)
            if cid in seen_ids:
                continue  # dedup no mesmo lote
            seen_ids.add(cid)
            allowed = c.get("context_political", {}).get("allowed_roles", [])
            if isinstance(allowed, str):
                allowed = [a for a in allowed.split(",") if a]
            ids.append(cid)
            docs.append(content)
            metadatas.append({
                "idx": len(ids) - 1,
                "allowed_roles": list(set(allowed)),
                "source": source,
                "page_number": page,
            })

        # Idempotência: upsert sobrescreve IDs existentes em vez de duplicar
        self.collection.upsert(ids=ids, documents=docs, metadatas=metadatas)

        # Estado em memória para BM25 e ACL
        self.bm25_corpus = docs
        self.bm25_roles = [set(m["allowed_roles"]) for m in metadatas]
        self.bm25_meta = metadatas
        self.bm25 = BM25Okapi([d.split() for d in docs]) if docs else None

    def _dense_scores(self, query: str, n_candidates: int) -> dict[str, float]:
        """Busca densa via Chroma; retorna {chunk_id: score normalizado}."""
        results = self.collection.query(query_texts=[query], n_results=n_candidates)
        ids = results["ids"][0] if results["ids"] else []
        distances = results["distances"][0] if results.get("distances") else []
        out = {}
        # Chroma retorna distância (menor = melhor): converte para score 0..1
        for cid, dist in zip(ids, distances):
            out[cid] = max(0.0, 1.0 - dist) if dist is not None else 0.0
        return out

    def _bm25_scores(self, query: str) -> list[float]:
        """Scores BM25 normalizados para 0..1 por chunk (índice posicional)."""
        if not self.bm25:
            return []
        raw = self.bm25.get_scores(query.split())
        if len(raw) == 0:
            return []
        mx = max(raw)
        mn = min(raw)
        span = (mx - mn) or 1.0
        return [(s - mn) / span for s in raw]

    def retrieve(self, query: str, k: int = 4, user_role: str = None) -> list[dict]:
        # Padrão NEGAR (Etapa 2): sem user_role, nenhuma busca
        if user_role is None:
            return []

        # Expansão de candidatos: busca mais que k para ACL não passar fome
        n_candidates = max(k * CANDIDATE_EXPANSION, k + 5)

        dense = self._dense_scores(query, n_candidates)
        bm25 = self._bm25_scores(query)

        w_dense, w_sparse = self.weights
        candidates = []
        for i, content in enumerate(self.bm25_corpus):
            roles = self.bm25_roles[i] if i < len(self.bm25_roles) else set()
            # ACL aplicada por candidato (não no top-k): viewer pula chunks admin
            if user_role not in roles:
                continue
            cid = self._chunk_id_by_idx(i)
            candidates.append({
                "chunk_id": cid,
                "content": content,
                "dense_score": dense.get(cid, 0.0),
                "bm25_score": bm25[i] if i < len(bm25) else 0.0,
                "source": self.bm25_meta[i]["source"],
                "page_number": self.bm25_meta[i]["page_number"],
            })

        if not candidates:
            return []

        # Fusão: score final = pesos declarados sobre scores normalizados
        for c in candidates:
            c["score"] = w_dense * c["dense_score"] + w_sparse * c["bm25_score"]

        candidates.sort(key=lambda c: c["score"], reverse=True)
        return candidates[:k]

    def _chunk_id_by_idx(self, idx: int) -> str:
        """Recupera o chunk_id estável a partir do índice posicional em memória."""
        meta = self.bm25_meta[idx]
        return _chunk_id(self.bm25_corpus[idx], meta["source"], meta["page_number"])
