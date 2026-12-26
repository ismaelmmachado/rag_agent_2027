# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 8 (métricas agregadas reais)
# Ref: PRODUCT.md / Seção 2
from fastapi import APIRouter
from app.observability.metrics import get_metrics

router = APIRouter()

@router.get("/metrics")
async def metrics():
    # Etapa 8: métricas agregadas de uso REAL (não zeros fixos)
    return get_metrics()
