# Ref: PRODUCT.md / Seção 2
from fastapi import APIRouter
router = APIRouter()

@router.get("/metrics")
async def metrics():
    return {"p95_latency_ms": 0, "total_cost_usd": 0.0, "cache_hit_rate": 0.0, "requests_total": 0}
