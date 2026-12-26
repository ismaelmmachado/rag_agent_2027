# Ref: OBSERVABILITY.md / RF-10
import structlog
import json
import logging

structlog.configure(
    processors=[
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(0),
)

def mask_query(query: str, keep: int = 8) -> str:
    """Mascara a pergunta para logs: mantém os N primeiros caracteres e
    substitui o resto — a pergunta crua não é exposta na trace (LGPD).
    Conforme Etapa 7 do plano de correção: política de mascaramento/retenção."""
    if not query:
        return ""
    if len(query) <= keep:
        return "*" * len(query)
    return query[:keep] + "…[mascarada]"


def log_request(request_id: str, user_id: str, query: str, plan: dict, retrieval_stats: dict, generation_stats: dict, errors: list):
    """Emit log JSON estruturado."""
    event = {
        "event": "request",
        "request_id": request_id,
        "user_id": user_id,
        "query": mask_query(query),  # mascarada — política de retenção (Etapa 7)
        "plan": plan,
        "retrieval_stats": retrieval_stats,
        "generation_stats": generation_stats,
        "errors": errors,
    }
    print(json.dumps(event))

def get_logger():
    return structlog.get_logger()
