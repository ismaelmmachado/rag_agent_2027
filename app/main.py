# Ref: PRODUCT.md / Seções 2,3,5
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
import uuid

from app.observability.logger import log_request
from app.core.security import sanitize_query, resolve_identity, apply_acl
from app.finops.budget import SessionBudget, calculate_cost

app = FastAPI()

class QueryRequest(BaseModel):
    question: str
    user_token: str

@app.post("/query")
async def query(req: QueryRequest, request: Request):
    request_id = str(uuid.uuid4())
    
    # Security
    query_limpa, bloqueada = sanitize_query(req.question)
    if bloqueada:
        log_request(request_id, "unknown", req.question, {}, {}, {}, ["injection_blocked"])
        raise HTTPException(status_code=400, detail="Query bloqueada")
    
    identity = resolve_identity(req.user_token)
    
    budget = SessionBudget()
    budget.check_budget()
    
    # Stub de resposta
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

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/metrics")
async def metrics():
    return {"p95_latency_ms": 0, "total_cost_usd": 0.0, "cache_hit_rate": 0.0, "requests_total": 0}
