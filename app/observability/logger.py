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

def log_request(request_id: str, user_id: str, query: str, plan: dict, retrieval_stats: dict, generation_stats: dict, errors: list):
    """Emit log JSON estruturado."""
    event = {
        "event": "request",
        "request_id": request_id,
        "user_id": user_id,
        "query": query,
        "plan": plan,
        "retrieval_stats": retrieval_stats,
        "generation_stats": generation_stats,
        "errors": errors,
    }
    print(json.dumps(event))

def get_logger():
    return structlog.get_logger()
