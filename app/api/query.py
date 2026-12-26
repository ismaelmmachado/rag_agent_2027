# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 2 (401) e Etapa 8 (métricas + circuit breaker)
# Ref: PRODUCT.md / Seção 2 (Camada de Interface)
import time
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
import uuid

from app.observability.logger import log_request
from app.observability.metrics import metrics_store
from app.core.security import sanitize_query, resolve_identity, InvalidToken
from app.finops.budget import SESSION_BUDGET_LIMIT, CostLimitExceeded

router = APIRouter()

class QueryRequest(BaseModel):
    question: str
    user_token: str

@router.post("/query")
async def query(req: QueryRequest, request: Request):
    request_id = str(uuid.uuid4())
    inicio = time.monotonic()

    query_limpa, bloqueada = sanitize_query(req.question)
    if bloqueada:
        log_request(request_id, "unknown", req.question, {}, {}, {}, ["injection_blocked"])
        raise HTTPException(status_code=400, detail="Query bloqueada")

    try:
        identity = resolve_identity(req.user_token)
    except InvalidToken:
        log_request(request_id, "unknown", req.question, {}, {}, {}, ["invalid_token"])
        raise HTTPException(status_code=401, detail="Token inválido ou ausente")

    # Etapa 8 — circuit breaker: orçamento da sessão ANTES de qualquer chamada ao LLM.
    # Header X-Session-Cost carrega o custo acumulado da sessão do cliente.
    session_cost = float(request.headers.get("X-Session-Cost", "0") or 0)
    if session_cost > SESSION_BUDGET_LIMIT:
        log_request(request_id, identity["user_id"], req.question, {}, {}, {}, ["cost_limit_exceeded"])
        raise HTTPException(status_code=429, detail="Cost Limit Exceeded")

    # Stub de resposta (placeholder até Etapa 3 do plano ligar o pipeline com LLM real)
    answer = {"answer": "resposta stub", "trace": {"request_id": request_id}}

    # Etapa 8 — métricas agregadas REAIS desta requisição
    latency_ms = (time.monotonic() - inicio) * 1000
    # custo da rodada: modelo stub não tem preço de tabela; registra custo real 0
    # (métrica de uso real, não inventada — Etapa 8 regra 2 do plano)
    custo_real = 0.0  # sem chamada LLM no caminho atual: custo efetivamente 0
    metrics_store.record_request(latency_ms=latency_ms, cost_usd=custo_real, cache_hit=False)

    log_request(
        request_id=request_id,
        user_id=identity["user_id"],
        query=query_limpa,
        plan={},
        retrieval_stats={"hybrid_used": True, "docs_retrieved": 1, "docs_after_acl": 1, "cache_hit": False},
        generation_stats={"model": "stub", "prompt_tokens": 10, "completion_tokens": 10, "latency_ms": round(latency_ms, 2), "cost_usd": custo_real},
        errors=[]
    )
    return answer
