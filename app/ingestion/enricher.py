# Ref: DATA_MODEL.md / RF-01
# Ref: PRODUCT.md

def enrich_chunk(chunk: dict) -> dict:
    """Enriquece o chunk com os 4 contextos."""
    # Validação obrigatória
    if "context_political" not in chunk or "allowed_roles" not in chunk["context_political"]:
        raise ValueError("context_political.allowed_roles ausente")
        
    # Enriquecimento (simulado para este stub)
    chunk["context_semantic"] = {"domain": "geral"}
    chunk["context_temporal"] = {"freshness_score": 1.0}
    chunk["context_operational"] = {"is_verified": True}
    
    return chunk
