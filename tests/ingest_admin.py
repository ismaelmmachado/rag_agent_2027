from app.ingestion.loader import ingest_document
from app.retrieval.hybrid import HybridRetriever
import tempfile

def ingest_admin():
    # Ingerir documentos admin
    chunks = ingest_document("data/documento_admin_teste.pdf", allowed_roles=["admin"], source="documento_admin_teste.pdf")
    r = HybridRetriever(persist_dir=tempfile.mkdtemp())
    r.index_documents(chunks)
    
    # Verificar chunks carregados
    # ...
    print(f"Chunks admin carregados: {len(r.bm25_corpus)}")

if __name__ == "__main__":
    ingest_admin()
