# Ref: DATA_MODEL.md / RF-01
import os
from pypdf import PdfReader

def enrich_chunk_local(chunk: dict) -> dict:
    """Enriquece o chunk com os 4 contextos (versão local sem deps)."""
    if "context_political" not in chunk or "allowed_roles" not in chunk["context_political"]:
        raise ValueError("context_political.allowed_roles ausente")
    chunk["context_semantic"] = {"domain": "geral"}
    chunk["context_temporal"] = {"freshness_score": 1.0}
    chunk["context_operational"] = {"is_verified": True}
    return chunk

def load_pdf(path: str) -> list[dict]:
    """Carrega PDF real com pypdf. Falha alto em PDF inválido (não gera chunk falso)."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"PDF não encontrado: {path}")
    
    reader = PdfReader(path)
    pages = []
    for p in reader.pages:
        text = p.extract_text() or ""
        pages.append(text)
    
    # Chunking por parágrafo: cada bloco de texto não-vazio é um chunk
    processed_chunks = []
    for i, text in enumerate(pages):
        if not text.strip():
            continue
        for paragrafo in text.split("\n"):
            paragrafo = paragrafo.strip()
            if len(paragrafo) < 20:  # ignora títulos/ruído muito curto
                continue
            chunk = {
                "content": paragrafo,
                "page_number": i + 1,
                "context_political": {"allowed_roles": ["admin", "viewer"] if "conselho" not in paragrafo.lower() else ["admin"]}
            }
            processed_chunks.append(enrich_chunk_local(chunk))
    if not processed_chunks:
        # fallback: página inteira como chunk
        for i, text in enumerate(pages):
            if text.strip():
                chunk = {"content": text, "context_political": {"allowed_roles": ["admin"]}}
                processed_chunks.append(enrich_chunk_local(chunk))
    return processed_chunks
