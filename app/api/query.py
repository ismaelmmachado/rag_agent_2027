# Ref: docs/rag-agent-2027-plano-correcao.md / Etapa 3 — fatia vertical real em /query
# Ref: PRODUCT.md / Seção 2 (Camada de Interface)
import time
import uuid
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app.observability.logger import log_request
from app.observability.audit import record_audit
from app.observability.metrics import metrics_store
from app.core.security import sanitize_query, resolve_identity, InvalidToken
from app.core.data_class import classe_mais_restritiva, rota_e_provedor
from app.finops.budget import SESSION_BUDGET_LIMIT, count_tokens, calculate_cost, budget_service
from app.retrieval.cache import SemanticCache
from app.retrieval.hybrid import HybridRetriever
from app.generation.generate import generate_answer, _CLASSE_REQUISICAO

router = APIRouter()

class QueryRequest(BaseModel):
    question: str
    user_token: str

# --- Estado do serviço: corpus indexado na subida (Etapa 3, passo 3) ---
RETRIEVER = None
CACHE = SemanticCache()


def init_service():
    """Indexa o corpus de demonstração na subida com papéis explícitos,
    incluindo documento admin de teste para provar ACL de ponta a ponta."""
    global RETRIEVER
    if RETRIEVER is not None:
        return RETRIEVER

    from app.ingestion.loader import ingest_document
    import tempfile

    chunks_publico = ingest_document(
        "data/Estatuto da IPI do Brasil.pdf",
        allowed_roles=["viewer", "admin"],
        source="estatuto_ipi.pdf",
        # Estatuto da IPI é documento público: classe declarada (8R).
        data_class="publica",
    )
    chunks_admin = ingest_document(
        "data/documento_admin_teste.pdf",
        allowed_roles=["admin"],
        source="documento_admin_teste.pdf",
        # Documento admin sintético de teste: classe interna declarada.
        data_class="interna",
    ) if __import__("os").path.exists("data/documento_admin_teste.pdf") else []

    chunks = chunks_publico + chunks_admin
    RETRIEVER = HybridRetriever(persist_dir=tempfile.mkdtemp())
    RETRIEVER.index_documents(chunks)
    return RETRIEVER



def _audita(request_id, role, decision, *, chunks=None, data_class="sensivel",
            model="local", route="local", provider="local", prompt_tokens=0,
            completion_tokens=0, cost_usd=0.0, latency_ms=0.0, cache_hit=False,
            trechos_neutralizados=0):
    """Registro de auditoria por resposta (issue #22): valores reais da
    requisição, sem conteúdo de chunk e sem pergunta crua."""
    record_audit({
        "request_id": request_id,
        "role": role,
        "decision": decision,
        "cache_hit": cache_hit,
        "data_class": data_class,
        "model": model,
        "route": route,
        "provider": provider,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "cost_usd": cost_usd,
        "latency_ms": round(latency_ms, 2),
        # Defesa contra injection (issue #24): quantos trechos do
        # contexto recuperado foram neutralizados nesta requisição.
        "injection": {
            "detectada": trechos_neutralizados > 0,
            "trechos_neutralizados": trechos_neutralizados,
        },
        "chunks": chunks or [],
    })

@router.post("/query")
async def query(req: QueryRequest, request: Request):
    request_id = str(uuid.uuid4())
    inicio = time.monotonic()
    erros = []

    # 1. Identidade
    try:
        identity = resolve_identity(req.user_token)
    except InvalidToken:
        log_request(request_id, "unknown", req.question, {}, {}, {}, ["invalid_token"])
        _audita(request_id, "unknown", "token_invalido")
        raise HTTPException(status_code=401, detail="Token inválido ou ausente")
    user_role = identity["role"]

    # 2. Sanitização
    query_limpa, bloqueada = sanitize_query(req.question)
    if bloqueada:
        log_request(request_id, identity["user_id"], req.question, {}, {}, {}, ["injection_blocked"])
        _audita(request_id, user_role, "recusa_injection")
        raise HTTPException(status_code=400, detail={"error": "Query bloqueada", "request_id": request_id})

    # 3. Circuit breaker antes da geração (Etapa 8: orçamento no servidor)
    try:
        budget_service.check_budget(identity["user_id"])
    except Exception:
        log_request(request_id, identity["user_id"], req.question, {}, {}, {}, ["cost_limit_exceeded"])
        _audita(request_id, user_role, "recusa_orcamento")
        raise HTTPException(status_code=429, detail={
            "error": "Cost Limit Exceeded", "request_id": request_id})

    # 4. Cache com papéis na chave
    cache_hit = False
    cached = CACHE.get(query_limpa, {user_role})
    if cached is not None:
        cache_hit = True
        metrics_store.record_request(
            latency_ms=(time.monotonic() - inicio) * 1000,
            cost_usd=0.0,
            cache_hit=True,
            data_class="sensivel",
        )
        log_request(
            request_id=request_id,
            user_id=identity["user_id"],
            query=query_limpa,
            plan={},
            retrieval_stats={"hybrid_used": True, "docs_retrieved": 0, "docs_after_acl": 0, "cache_hit": True},
            # Cache não guarda a classe da geração original: assume a
            # mais restritiva no log (nunca rebaixa em silêncio).
            generation_stats={"model": "cache", "prompt_tokens": 0, "completion_tokens": 0, "latency_ms": round((time.monotonic() - inicio) * 1000, 2), "cost_usd": 0.0, "data_class": "sensivel", "route": "local", "provider": "local"},
            errors=erros,
        )
        _audita(request_id, user_role, "cache", model="cache",
                latency_ms=(time.monotonic() - inicio) * 1000, cache_hit=True)
        return {**cached, "request_id": request_id}

    # 4. Retrieval autorizado sobre corpus indexado na subida
    retriever = init_service()
    resultados = retriever.retrieve(query_limpa, k=4, user_role=user_role)
    # Defesa em profundidade (issue #24): re-checa a ACL no /query.
    # Chunk com allowed_roles declarado e papel fora dele nunca entra
    # no contexto, mesmo se um retriever o devolver por engano.
    resultados = [
        r for r in resultados
        if not r.get("allowed_roles") or user_role in r["allowed_roles"]
    ]

    # 5. Geração (fallback determinístico; LLM quando configurado)
    context_chunks = [
        {"content": r["content"], "source": r["source"], "page_number": r.get("page_number", 0), "data_class": r.get("data_class", "sensivel")}
        for r in resultados
    ]
    # Classe da requisição: a mais restritiva entre os chunks usados
    # (sem chunk, desconhecida -> sensivel). É ela que a política de
    # roteamento (issue #12) usa para decidir a rota permitida.
    data_class = classe_mais_restritiva(c["data_class"] for c in context_chunks)
    _CLASSE_REQUISICAO.set(data_class)
    gerado = generate_answer(question=query_limpa, context_chunks=context_chunks)
    answer = gerado["answer"]
    citacoes = gerado.get("citations", [])

    # Resposta com citações ou recusa
    resposta = {"answer": answer, "citations": citacoes, "request_id": request_id}

    # 6. Cache do resultado (papel na chave)
    CACHE.set(query_limpa, {user_role}, resposta)

    # 7. Log e métricas reais da rodada
    latency_ms = (time.monotonic() - inicio) * 1000
    docs_retrieved = len(resultados)
    docs_after_acl = len(resultados)
    
    # Cálculo de tokens e custo reais (Etapa 3 / Etapa 8)
    # prompt_tokens estimado: question + context
    context_text = "\n".join([c["content"] for c in context_chunks])
    # Tokens reais do provedor quando houve gateway; estimativa local
    # só no caminho determinístico.
    p_tokens = gerado.get("prompt_tokens") or count_tokens(req.question + context_text)
    c_tokens = gerado.get("completion_tokens") or count_tokens(answer)
    model_used = gerado.get("generator", "deterministico-grounded")
    cost_usd = calculate_cost(p_tokens, c_tokens, model_used)
    
    # Registra custo no servidor (Etapa 8)
    budget_service.add_cost(identity["user_id"], cost_usd)

    metrics_store.record_request(latency_ms=latency_ms, cost_usd=cost_usd, cache_hit=False, data_class=data_class)
    log_request(
        request_id=request_id,
        user_id=identity["user_id"],
        query=query_limpa,
        plan={},
        retrieval_stats={"hybrid_used": True, "docs_retrieved": docs_retrieved, "docs_after_acl": docs_after_acl, "cache_hit": False},
        generation_stats={
            "model": model_used,
            "prompt_tokens": p_tokens,
            "completion_tokens": c_tokens,
            "latency_ms": round(latency_ms, 2),
            "cost_usd": cost_usd,
            # Auditoria da política de gateway (issue #12): classe,
            # rota e provedor reais, sem conteúdo sensível.
            "data_class": data_class,
            "route": gerado.get("route") or rota_e_provedor(model_used)[0],
            "provider": gerado.get("provider") or rota_e_provedor(model_used)[1],
        },
        errors=erros,
    )
    if model_used.startswith("recusa"):
        decisao = "recusa_grounding"
    elif citacoes:
        decisao = "resposta_com_citacao"
    else:
        decisao = "resposta_sem_citacao"
    _audita(
        request_id, user_role, decisao,
        chunks=[{
            "chunk_id": r.get("chunk_id", ""), "source": r.get("source", ""),
            "page_number": r.get("page_number", 0),
            "data_class": r.get("data_class", "sensivel"),
        } for r in resultados],
        data_class=data_class, model=model_used,
        route=gerado.get("route") or rota_e_provedor(model_used)[0],
        provider=gerado.get("provider") or rota_e_provedor(model_used)[1],
        prompt_tokens=p_tokens, completion_tokens=c_tokens,
        cost_usd=cost_usd, latency_ms=latency_ms,
        trechos_neutralizados=gerado.get("trechos_neutralizados", 0),
    )
    return resposta
