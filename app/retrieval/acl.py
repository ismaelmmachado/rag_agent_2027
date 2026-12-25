# Ref: SECURITY_GOVERNANCE.md / RF-07
def filter_by_acl(docs: list[dict], user_role: str) -> list[dict]:
    """Filtra documentos conforme allowed_roles do usuário."""
    return [d for d in docs if user_role in d.get("context_political", {}).get("allowed_roles", [])]
