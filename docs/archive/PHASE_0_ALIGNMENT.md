> **ARQUIVADO em 2026-12-31 (issue #36).** Documento histórico, não descreve o estado atual: alinhamento da fase 0, anterior ao código atual. Estado vigente: README.md, CHECKLIST.md e MANUAL.md.

# PHASE_0_ALIGNMENT.md

## 1. Resumo do Objetivo do Produto
- Construir um agente RAG ("P3: Workflow Agent") para ambientes empresariais.
- Implementar um sistema determinístico (Plan-and-Execute) com foco em governança (ACL), observabilidade (tracing), FinOps (orçamento/cache) e qualidade (RAGAS).
- Foco em rastreabilidade: cada decisão do agente deve ser auditável.
- Modelo de deployment focado em API/CLI (FastAPI) com persistência local (ChromaDB).
- "Regra de Ouro": Comportamento rastreável, determinístico e mensurável (proibido loops ReAct/mágica implícita).

## 2. As 7 Camadas da Arquitetura
1.  **Interface:** FastAPI
2.  **Segurança/Identidade:** Autenticação e ACL
3.  **Orquestração (Agente):** Plan-and-Execute
4.  **Recuperação (Retrieval):** Híbrida + Reranker + Cache
5.  **Contexto/Dados:** 4 camadas de metadados
6.  **Geração:** LLM com Model Tiering
7.  **Observabilidade/FinOps:** Logging, tracing e controle de orçamento

## 3. Critérios de Aceite (Definition of Done)
1. `pytest` com cobertura > 80% no core.
2. Golden Set com Faithfulness > 0.85 e Context Recall > 0.80.
3. 100% bloqueio em 10 payloads de prompt injection.
4. ACL validado (viewer não acessa admin).
5. Observabilidade completa (latência, custo, cache hit).
6. API (Swagger) funcional.

## 4. Ambiguidades e Itens Quentes
- **Chave de API:** `.env` está sem `OPENAI_API_KEY` (placeholder inserido).
- **Dados:** Pasta `data/` inexistente e `golden_set.json` faltando (necessário para testes).
- **Monitoramento:** `scripts/monitor.py` precisa ser finalizado com o código de baseline real posteriormente.
