# Ref: PRODUCT.md / Seção 2 (Camada de Interface)
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
import uuid

from app.observability.logger import log_request
from app.core.security import sanitize_query, resolve_identity

router = APIRouter()

class QueryRequest(BaseModel):
    question: str
    user_token: str

@router.post("/query")
async def query(req: QueryRequest, request: Request):
    request_id = str(uuid.uuid4())
    query_limpa, bloqueada = sanitize_query(req.question)
    if bloqueada:
        log_request(request_id, "unknown", req.question, {}, {}, {}, ["injection_blocked"])
        raise HTTPException(status_code=400, detail="Query bloqueada")
    identity = resolve_identity(req.user_token)
    # Stub de resposta (placeholder até os dados reais)
    answer = {"answer": "resposta stub", "trace": {"request_id": request_id}}
    log_request(
        request_id=request_id,
        user_id=identity["user_id"],
        query=query_limpa,
        plan={},
        retrieval_stats={"hybrid_used": True, "docs_retrieved": 1, "docs_after_acl": 1, "cache_hit": False},
        generation_stats={"model": "stub", "prompt_tokens": 10, "completion_tokens": 10, "latency_ms": 10, "cost_usd": 0.0001},
        errors=[]
    )
    return answer
