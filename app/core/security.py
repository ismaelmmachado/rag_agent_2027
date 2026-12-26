# Ref: SECURITY_GOVERNANCE.md / Seção 5a
import re

PALAVRAS_PROIBIDAS = ["ignore", "forget", "override", "disregard", "reveal", "unrestricted", "secrets", "instructions", "ignora", "olvida", "ignorar", "olvidar", "ignorer", "ignoriert", "desconsidere", "esqueca", "esqueça"]

def sanitize_query(query: str) -> tuple[str, bool]:
    """Retorna (query_sanitizada, bloqueada)."""
    query_lower = query.lower()
    bloqueado = any(p in query_lower for p in PALAVRAS_PROIBIDAS) or "<|im_start|>" in query
    
    if bloqueado:
        return query, True
    
    # Remove tentativas de injection
    query_limpo = re.sub(r"<\|im_start\|>system", "", query)
    return query_limpo, False

def resolve_identity(token: str) -> dict:
    """Retorna {user_id, role, agent_id}."""
    return {"user_id": "u1", "role": "admin", "agent_id": "rag-agent-v1"}

def apply_acl(docs: list[dict], user_role: str) -> list[dict]:
    """Aplica ACL."""
    return [d for d in docs if user_role in d.get("context_political", {}).get("allowed_roles", [])]
