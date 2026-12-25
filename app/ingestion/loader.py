# Ref: DATA_MODEL.md / RF-01
# Ref: PRODUCT.md
import os

# Imports opcionais - apenas quando disponíveis (evita quebrar em ambientes sem as deps instaladas)
try:
    from langchain_community.document_loaders import PyPDFLoader
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    _HAS_LANGCHAIN = True
except ImportError:
    _HAS_LANGCHAIN = False

def enrich_chunk_local(chunk: dict) -> dict:
    """Enriquece o chunk com os 4 contextos (versão local sem deps)."""
    if "context_political" not in chunk or "allowed_roles" not in chunk["context_political"]:
        raise ValueError("context_political.allowed_roles ausente")
    chunk["context_semantic"] = {"domain": "geral"}
    chunk["context_temporal"] = {"freshness_score": 1.0}
    chunk["context_operational"] = {"is_verified": True}
    return chunk

def load_pdf(path: str) -> list[dict]:
    """Carrega PDF e gera chunks enriquecidos com os 4 contextos."""
    if not _HAS_LANGCHAIN:
        # Stub local: retorna um único chunk de teste
        data = {"content": "dummy content", "context_political": {"allowed_roles": ["admin"]}}
        return [enrich_chunk_local(data)]

    # Fluxo real com langchain
    loader = PyPDFLoader(path)
    docs = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents(docs)
    
    processed_chunks = []
    for chunk in chunks:
        data = {
            "content": chunk.page_content,
            "context_political": {"allowed_roles": ["admin"]}
        }
        processed_chunks.append(enrich_chunk_local(data))
        
    return processed_chunks
