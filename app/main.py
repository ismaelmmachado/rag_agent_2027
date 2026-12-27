# Ref: PRODUCT.md / Seção 2 (Camada de Interface)
from fastapi import FastAPI
from app.api.query import router as query_router
from app.api.health import router as health_router
from app.api.metrics import router as metrics_router
from app.api.audit import router as audit_router
from app.api.frontend import router as frontend_router
from app.observability.middleware import add_request_id_middleware

app = FastAPI()
app.middleware("http")(add_request_id_middleware)

app.include_router(query_router)
app.include_router(health_router)
app.include_router(metrics_router)
app.include_router(audit_router)
app.include_router(frontend_router)
