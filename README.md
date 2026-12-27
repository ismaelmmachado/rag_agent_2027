# rag_agent_2027 — Protótipo de Arquitetura RAG Governável

> **Status: protótipo educacional.** A arquitetura está descrita e parcialmente implementada, mas o **caminho principal ainda não está ligado**: `POST /query` hoje retorna uma resposta stub sem consultar planner, retrieval, cache ou LLM. A validação de qualidade está em andamento — nenhuma métrica de RAGAS foi medida com dados reais.
> Plano de correção em andamento: [`docs/rag-agent-2027-plano-correcao.md`](docs/rag-agent-2027-plano-correcao.md) · Baseline: [`docs/validation/BASELINE_2026-12-26.md`](docs/validation/BASELINE_2026-12-26.md)

## O que é

Um sistema de referência para estudo de engenharia de RAG governável (**P3: Workflow Agent**, taxonomia NeurIPS): agente determinístico (Plan-and-Execute, sem loops ReAct), controle de acesso por papel (ACL), orçamento por sessão (FinOps), observabilidade estruturada e contexto em 4 camadas (semântico, temporal, operacional, político) nos metadados dos chunks.

**Atenção:** as descrições abaixo são a arquitetura alvo. Ver em [Estado real](#estado-real-do-código) o que está efetivamente implementado e testado.

## Estado real do código (2026-12-26)

| Componente | Implementado | Testado | Observação |
|---|---|---|---|
| API FastAPI (`/query`, `/health`, `/metrics`) | ✅ | ✅ 30 passed, 1 skipped | `/query` retorna **stub**; caminho principal não ligado (Etapa 3 do plano) |
| Sanitização de prompt injection | ✅ | ✅ 6/6 passed | Camada auxiliar com 100% de falsos positivos validados; mascaramento de logs |
| ACL no retrieval (pré top-k) e no cache (roles na chave) | ✅ | ✅ | Segunda barreira (`filter_by_acl`) também testada |
| Identidade (`resolve_identity`) | ⚠️ | ⚠️ | **Aceita qualquer token** — a Etapa 2 do plano corrige (padrão negar) |
| Ingestão de PDF (pypdf, chunking estrutural) | ✅ | ✅ | `allowed_roles` explícito obrigatório (sem papéis → quarentena); contextos reais do loader: político (papéis), operacional (`is_verified=False`, nada nasce verificado) e temporal (freshness só com `doc_date`); sem contexto semântico/domain — o stub que inventava foi removido (Etapa 5R) |
| Retrieval híbrido | ✅ | ✅ | Fusão BM25 + denso opcional (embeddings `paraphrase-multilingual-MiniLM-L12-v2` via `sentence-transformers`, dependência opcional; sem ela, só BM25 e `dense_available=False`); reinício reconstrói estado; corpus múltiplo; ACL sem fome |
| Cache semântico | ⚠️ | ⚠️ | Chave por string exata (não semântico), sem TTL, não usado pela API — Etapa 3 corrige |
| Planner/Executor (Plan-and-Execute) | ✅ (isolado) | ✅ | Não integrado ao `/query` |
| FinOps (budget, `CostLimitExceeded`) | ✅ | ✅ | Orçamento acumulado no servidor por usuário, header do cliente ignorado, 429 antes da geração; custo dos tokens reais; log com classe/rota/provedor e `/metrics` com `cost_by_data_class` (Etapa 8R) |
| Observabilidade (logger JSON, middleware X-Request-ID) | ✅ | ✅ | Estatísticas no `/query` são fixas, não reais |
| Reranker MLP | ❌ removido (Etapa 9R) | — | Medido com/sem no golden set (recall@4 0,65 contra 0,60 no teste, latência ~16x); removido por não haver fonte de rótulos de treino fora do instrumento de avaliação — ver `docs/validation/ETAPA9R_RELATORIO.md` |
| RAGAS / golden set | ❌ | ❌ | Golden set é placeholder; métricas nunca medidas — Etapa 6 corrige |

**Cobertura:** 85% (`pytest --cov=app`) — ver [Baseline](docs/validation/BASELINE_2026-12-26.md).

## Arquitetura alvo (o que as specs descrevem)

```text
Interface (FastAPI) → Segurança/Identidade → Orquestração (Plan-and-Execute)
    → Recuperação (híbrida + Cache) → Contexto/Dados (4 camadas)
    → Geração (LLM + Model Tiering) → Observabilidade/FinOps
```

Especificações completas em `docs/` (PRODUCT, ARCHITECTURE, DATA_MODEL, AGENT_SPEC, SECURITY_GOVERNANCE, EVALUATION_FINOPS, OBSERVABILITY).

## Endpoints

| Método | Rota | Estado |
|---|---|---|
| POST | `/query` | Responde, mas com **stub** (Etapa 3 do plano ligará o pipeline real) |
| GET | `/health` | Funcional |
| GET | `/metrics` | Agrega uso real da rodada: requisições, latência p95, custo total e custo por classe de dado (Etapa 8R) |

Swagger UI em `/docs` (funcional, testado).

## Como rodar

```bash
# Dependências (Python 3.12+)
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Configuração: copie o exemplo e ajuste os tokens.
# Sem APP_TOKENS configurado, /query nega tudo (401) — padrão negar.
cp .env.example .env
# Edite .env: APP_TOKENS=tok_viewer_exemplo:viewer,tok_admin_exemplo:admin
# Chaves de LLM são opcionais: sem chave, a geração usa o fallback
# determinístico local. Carregue as variáveis no shell:
set -a; source .env; set +a

# Testes com cobertura (python -m pytest: o binário pytest direto
# quebra a coleta com ModuleNotFoundError: No module named 'app')
python -m pytest tests/ --cov=app --cov-fail-under=80

# Servidor
uvicorn app.main:app --reload

# Primeira pergunta autenticada (user_token deve existir em APP_TOKENS)
curl -X POST localhost:8000/query -H 'Content-Type: application/json' \
  -d '{"question": "Qual o papel do conselho?", "user_token": "tok_viewer_exemplo"}'
```

Com Docker: `cp .env.example .env`, ajuste `APP_TOKENS` e rode
`docker compose up --build` — o Compose injeta as variáveis do `.env`.

Documentação de implantação para comunidades: [`DEPLOYMENT_CHURCH.md`](DEPLOYMENT_CHURCH.md).

## Documentação de apoio

- [`docs/rag-agent-2027-plano-correcao.md`](docs/rag-agent-2027-plano-correcao.md) — plano de correção em 10 etapas (fonte da verdade do que falta)
- [`docs/validation/`](docs/validation/) — relatórios de validação com evidências
- [`PENDING_INPUTS.md`](PENDING_INPUTS.md) — pendências de input humano
- [`CASES.md`](CASES.md) — casos de aplicação pretendidos
- [`GLOSSARY.md`](GLOSSARY.md), `docs/adr/` — vocabulário de domínio

## Regras de governança (alvo)

1. Determinismo: planner temperature=0; proibido `create_react_agent`/loops ReAct (`AGENT_SPEC.md`)
2. ACL: nenhum chunk incompatível chega ao prompt do LLM (`SECURITY_GOVERNANCE.md`)
3. FinOps: `SESSION_BUDGET_LIMIT = 0.05 USD` por sessão
4. Auditabilidade: decisões logadas em JSON estruturado (`OBSERVABILITY.md`)
5. Rastreabilidade: cada arquivo carrega `# Ref: <doc> / <requisito>`

## Manutenção

Antes de declarar qualquer tarefa concluída, rode `python3 scripts/check_readme.py` — o README deve refletir o código.
