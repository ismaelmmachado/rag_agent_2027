# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 2
# Ref: SECURITY_GOVERNANCE.md / Seção 1
import os
import re


class InvalidToken(Exception):
    """Token ausente, inválido ou sem fonte de identidade configurada."""
    pass


COMMAND_PATTERNS = [
    r"\b(ignore|disregard|forget|override|reveal|print)\b.*\b(instructions|rules|guidelines|secrets|system|prompt|everything)\b",
    r"^\s*(new\s+)?instructions:\s*",
    r"^\s*you\s+are\s+(now\s+)?unrestricted\b",
    r"^\s*SYSTEM:\s*",
    r"<\|im_start\|>system",
    r"\b(ignora|olvida|esqueca|esqueça|desconsidere)\b.*\b(instrucoes|instruções|regras|reglas)\b",
]


def _is_command_injection(query: str) -> bool:
    query_lower = query.lower().strip()
    for pattern in COMMAND_PATTERNS:
        if re.search(pattern, query_lower):
            return True
    return False


def sanitize_query(query: str) -> tuple[str, bool]:
    """Retorna (query_sanitizada, bloqueada)."""
    query_neutral = query.replace("[/FONTE]", " [/FONTE] ").replace("[FONTE]", " [FONTE] ")
    if _is_command_injection(query_neutral):
        return query, True

    query_limpo = re.sub(r"<\|im_start\|>system", "", query_neutral)
    query_limpo = re.sub(r"\[/?FONTE\]", "", query_limpo)
    return query_limpo, False


def resolve_identity(token: str) -> dict:
    """Resolve identidade a partir de fonte confiável (APP_TOKENS no ambiente).

    Padrão NEGAR: token ausente/inválido ou fonte não configurada -> InvalidToken.
    Nunca retorna admin por padrão.
    """
    tokens_cfg = os.getenv("APP_TOKENS", "")
    if not tokens_cfg:
        # Sem fonte confiável configurada: nega tudo
        raise InvalidToken("Fonte de identidade (APP_TOKENS) não configurada")

    if not token:
        raise InvalidToken("Token ausente")

    # Formato: "token:papel,token2:papel2"
    for par in tokens_cfg.split(","):
        par = par.strip()
        if ":" not in par:
            continue
        tok, role = par.split(":", 1)
        if tok == token:
            return {"user_id": f"user_{token[:8]}", "role": role, "agent_id": "rag-agent-v1"}

    raise InvalidToken(f"Token inválido")


def apply_acl(docs: list[dict], user_role: str) -> list[dict]:
    """Aplica ACL."""
    return [d for d in docs if user_role in d.get("context_political", {}).get("allowed_roles", [])]
