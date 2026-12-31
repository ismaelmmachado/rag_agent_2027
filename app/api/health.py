# Ref: PRODUCT.md / Seção 2
# Ref: issue #35 — ambiente de retrieval declarado, sem carregar modelo
from fastapi import APIRouter

from app.retrieval.hybrid import resolve_embed_timeout_s, resolve_retrieval_mode

router = APIRouter()

@router.get("/health")
async def health():
    # Declara o modo configurado (RAG_RETRIEVAL_MODE) sem inicializar o
    # serviço nem carregar/baixar o modelo de embedding. Se o retriever
    # já existe, declara também se o denso está de fato disponível.
    mode, detalhe = resolve_retrieval_mode()
    retrieval = {
        "mode": mode,
        "timeout_s": resolve_embed_timeout_s(),
        "detalhe": detalhe,
    }
    from app.api import query as query_mod

    if query_mod.RETRIEVER is not None:
        # mode continua o configurado no ambiente; o estado efetivo do
        # serviço já inicializado vai declarado à parte, sem sobrescrever.
        retrieval["servico"] = query_mod.RETRIEVER.retrieval_status()
    return {"status": "ok", "retrieval": retrieval}
