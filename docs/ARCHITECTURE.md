
---

## Documento 2: `ARCHITECTURE.md` (Diagrama e Fluxo)

```markdown
# ARCHITECTURE.md

## 1. Fluxo de Dados (Query Lifecycle)
```mermaid
sequenceDiagram
    participant U as User/Client
    participant API as FastAPI
    participant SEC as Security/Identity
    participant CACHE as Semantic Cache
    participant AG as Plan-and-Execute
    participant RET as Hybrid Retrieval
    participant LLM as LLM Provider
    participant OBS as Observability
    participant FIN as FinOps

    U->>API: POST /query {question, user_token}
    API->>SEC: Validate & resolve identity
    SEC-->>API: {user_id, role, agent_id}
    API->>OBS: Start Trace (request_id)
    API->>FIN: Init Session Budget
    API->>CACHE: Check semantic cache
    alt Cache Hit
        CACHE-->>API: Cached Response
        API->>OBS: Log Cache Hit & Cost=0
    else Cache Miss
        API->>AG: Generate Plan (question, role)
        AG->>LLM: Plan Prompt (JSON schema)
        LLM-->>AG: JSON Plan
        AG->>RET: Execute Step 1 (Search)
        RET->>RET: Hybrid Search + ACL Filter
        RET->>RET: Rerank (MLP)
        RET-->>AG: Top-K Docs
        AG->>LLM: Generate Answer (Docs + Plan)
        LLM-->>AG: Answer
        AG-->>API: Final Answer
        API->>FIN: Calculate Cost, check budget
        API->>OBS: Log full trace
    end
    API-->>U: JSON Response

## Componentes
- **RetrievalService**: serviço de recuperação híbrida (densa + BM25 + reranker)
- **LLMClient**: cliente do LLM com Model Tiering
