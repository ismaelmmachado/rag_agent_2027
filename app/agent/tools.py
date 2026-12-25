# Ref: AGENT_SPEC.md
# Tools da registry
TOOLS_REGISTRY = ["search_documents", "request_human_approval"]

def search_documents(query: str, k: int = 4) -> list[dict]:
    """Stub de busca (retorna lista vazia por enquanto)."""
    return []

def request_human_approval() -> dict:
    """Retorna status PENDING_HITL."""
    return {"status": "PENDING_HITL"}
