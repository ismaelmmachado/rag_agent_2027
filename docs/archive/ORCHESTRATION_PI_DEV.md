> **ARQUIVADO em 2026-12-31 (issue #36).** Documento histórico, não descreve o estado atual: modelo de orquestração de outro agente, superado pelo protocolo do AGENTS.md. Estado vigente: README.md, CHECKLIST.md e MANUAL.md.

# `ORCHESTRATION_PI_DEV.md` — Documento de Orquestração para o Agente `pi.dev`

> **Destinatário:** Agente de codificação `pi.dev`
> **Objetivo:** Construir o projeto `rag_agent_2027` seguindo o pacote de especificações em `docs/`, de forma incremental, validável e auditável.
> **Regra de Ouro:** Nunca avance de fase sem evidência (saída de teste) de que a fase anterior passou.

---

## 0. Instruções Iniciais para o `pi.dev`

Você é um agente de codificação que vai construir o projeto **Sistema de Referência: Agente RAG Governável (Edição 2027)**. Antes de escrever **qualquer linha de código**, execute o **Protocolo de Validação de Pré-Requisitos** (Seção 1). Se qualquer item falhar, **pare** e reporte ao operador humano.

Você **não** deve:
- Inventar credenciais (`OPENAI_API_KEY`, tokens, etc.).
- Usar `create_react_agent` ou loops ReAct (proibido por `AGENT_SPEC.md`).
- "Melhorar" testes para que passem.
- Avançar de fase sem rodar e colar a saída dos testes.
- Criar arquivos fora da estrutura definida em `PRODUCT.md` Seção 7.
- Tomar decisões de escopo não previstas nos documentos.

Você **deve**:
- Ler o documento relevante à fase atual **antes** de codar.
- Anexar mentalmente `PRODUCT.md` como contrato mestre em todas as fases.
- Rodar `pytest` e colar a saída completa antes de declarar uma fase concluída.
- Se um teste falhar, reportar a falha e propor **2 opções de correção** antes de aplicar qualquer uma.
- Manter rastreabilidade: cada arquivo criado deve ter um comentário no topo referenciando o documento e o requisito que o originou (ex.: `# Ref: DATA_MODEL.md / RF-01`).

---

## 1. Protocolo de Validação de Pré-Requisitos (EXECUTAR PRIMEIRO)

Antes de qualquer código, execute os checks abaixo **em ordem** e produza um relatório `PREFLIGHT_REPORT.md` na raiz do projeto.

### 1.1 Verificar estrutura de pastas e arquivos obrigatórios

Execute (ou equivalente em Python) e verifique se **todos** existem:

```bash
# Estrutura mínima esperada
test -d docs/ && echo "OK docs/"
test -d data/ && echo "OK data/"
test -f .env && echo "OK .env"
test -f data/documento_exemplo.pdf && echo "OK PDF"
test -f data/golden_set.json && echo "OK golden_set"
```

### 1.2 Verificar os 7 documentos de especificação em `docs/`

Todos os arquivos abaixo **DEVEM** existir em `docs/`. Se algum faltar, **PARE** e reporte.

| # | Arquivo | Conteúdo esperado (verificação mínima) |
|---|---|---|
| 1 | `docs/PRODUCT.md` | Deve conter as strings: `P3: Workflow Agent`, `RAGAS`, `ACL`, `HITL`, `FinOps`, `Definition of Done` |
| 2 | `docs/ARCHITECTURE.md` | Deve conter: `sequenceDiagram`, `RetrievalService`, `LLMClient` |
| 3 | `docs/DATA_MODEL.md` | Deve conter: `context_semantic`, `context_temporal`, `context_operational`, `context_political`, `allowed_roles` |
| 4 | `docs/AGENT_SPEC.md` | Deve conter: `Plan-and-Execute`, `TOOLS_REGISTRY`, `PENDING_HITL`, `create_react_agent` (na regra de proibição) |
| 5 | `docs/SECURITY_GOVERNANCE.md` | Deve conter: `agent_id`, `filter_by_acl`, `prompt injection`, `PendingAction` |
| 6 | `docs/EVALUATION_FINOPS.md` | Deve conter: `faithfulness`, `SESSION_BUDGET_LIMIT`, `semantic cache`, `Model Tiering` |
| 7 | `docs/OBSERVABILITY.md` | Deve conter: `request_id`, `retrieval_stats`, `generation_stats`, `baseline.json` |

### 1.3 Verificar o script de monitoramento (`monitor.py`)

O arquivo `scripts/monitor.py` (descrito em `OBSERVABILITY.md` Seção 2) **DEVE** existir. Se não existir, **crie-o agora** antes de prosseguir, com o seguinte conteúdo mínimo:

```python
# scripts/monitor.py
# Ref: OBSERVABILITY.md / Seção 2 — Behavioral Baseline
# Este script roda a cada hora e compara métricas agregadas com baseline.json.
# Alerta se latência P95 > 2x baseline ou custo médio > 1.5x baseline.

import json
import os
from pathlib import Path
from datetime import datetime

BASELINE_PATH = Path("baseline.json")
LOG_DIR = Path("logs")

def carregar_baseline():
    if not BASELINE_PATH.exists():
        return {"p95_latency_ms": 4000, "avg_cost_usd": 0.005, "cache_hit_rate": 0.3}
    return json.loads(BASELINE_PATH.read_text(encoding="utf-8"))

def coletar_metricas_recentes():
    # Placeholder: em produção, leria logs estruturados de LOG_DIR
    # Por ora, retorna zeros para não falhar na primeira execução.
    return {"p95_latency_ms": 0, "avg_cost_usd": 0.0, "cache_hit_rate": 0.0}

def verificar_alertas(metricas, baseline):
    alertas = []
    if metricas["p95_latency_ms"] > baseline["p95_latency_ms"] * 2:
        alertas.append(f"LATÊNCIA P95 acima de 2x baseline: {metricas['p95_latency_ms']}ms")
    if metricas["avg_cost_usd"] > baseline["avg_cost_usd"] * 1.5:
        alertas.append(f"CUSTO MÉDIO acima de 1.5x baseline: {metricas['avg_cost_usd']}")
    return alertas

if __name__ == "__main__":
    baseline = carregar_baseline()
    metricas = coletar_metricas_recentes()
    alertas = verificar_alertas(metricas, baseline)
    print(f"[{datetime.utcnow().isoformat()}] Baseline: {baseline}")
    print(f"[{datetime.utcnow().isoformat()}] Métricas: {metricas}")
    if alertas:
        for a in alertas:
            print(f"ALERTA: {a}")
    else:
        print("OK: nenhum alerta disparado.")
```

### 1.4 Verificar o `golden_set.json`

O arquivo `data/golden_set.json` **DEVE**:
- Ser JSON válido.
- Conter uma lista de **pelo menos 50 itens**.
- Cada item deve ter as chaves `pergunta`, `resposta_esperada`, `dificuldade`.
- A distribuição de `dificuldade` deve ser aproximadamente: 10 `facil`, 20 `media`, 10 `dificil`, 5 `ambiguo`, 5 `fora_do_escopo`.

Se faltar ou estiver incompleto, **PARE** e reporte ao operador. Você **não** deve gerar dados de golden set por conta própria — é responsabilidade do operador.

### 1.5 Verificar o `.env`

O arquivo `.env` **DEVE** conter `OPENAI_API_KEY=...` (valor não vazio). Se ausente, **PARE**.

### 1.6 Verificar Python e dependências básicas

```bash
python --version  # DEVE ser >= 3.12
pip --version
```

### 1.7 Produzir `PREFLIGHT_REPORT.md`

Gere o relatório com esta estrutura:

```markdown
# PREFLIGHT_REPORT.md
## Data: <ISO8601>
## Status geral: PASS | FAIL

### 1. Estrutura de pastas
- docs/: OK/FALHOU
- data/: OK/FALHOU
- .env: OK/FALHOU
- data/documento_exemplo.pdf: OK/FALHOU
- data/golden_set.json: OK/FALHOU

### 2. Documentos de especificação (7/7)
| Arquivo | Existe | Strings esperadas encontradas |
|---|---|---|
| PRODUCT.md | OK | ... |
| ... | ... | ... |

### 3. scripts/monitor.py
- Existe: OK/FALHOU
- Foi criado nesta execução: SIM/NÃO

### 4. golden_set.json
- JSON válido: OK/FALHOU
- Total de itens: N
- Distribuição por dificuldade: {...}

### 5. .env
- OPENAI_API_KEY presente: OK/FALHOU (sem exibir valor)

### 6. Python
- Versão: 3.12.x
```

**Se Status geral = FAIL, PARE. Não prossiga para a Fase 0.**

---

## 2. Fases de Construção (Executar em Ordem)

Cada fase tem: (a) documento a ler, (b) arquivos a criar, (c) critério de aceite, (d) formato de reporte.

### Fase 0 — Alinhamento (sem código)

**Ler:** `docs/PRODUCT.md` integralmente.

**Ação:** Produzir `PHASE_0_ALIGNMENT.md` na raiz com:
1. Resumo em 5 bullets do objetivo do produto.
2. Lista das 7 camadas da arquitetura na ordem de implementação.
3. Lista dos 6 critérios de aceite (Definition of Done) da Seção 5 do `PRODUCT.md`.
4. Lista de ambiguidades ou conflitos encontrados nos documentos.

**Critério de aceite:** `PHASE_0_ALIGNMENT.md` existe e contém os 4 itens.

**Reporte:** Cole o conteúdo do arquivo no chat.

**Regra:** Não escreva código nesta fase. Não crie arquivos em `app/`.

---

### Fase 1 — Fundação de Dados

**Ler:** `docs/DATA_MODEL.md` + `docs/PRODUCT.md` (Seção 3, RF-01).

**Criar:**
- `app/__init__.py`, `app/ingestion/__init__.py`
- `app/ingestion/enricher.py` — função `enrich_chunk(chunk: dict) -> dict` com os 4 contextos. Levanta `ValueError` se `allowed_roles` ausente.
- `app/ingestion/loader.py` — `load_pdf(path) -> list[Document]` com `PyPDFLoader`, `RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)`, chama `enrich_chunk`, persiste em ChromaDB em `./chroma_db`.
- `tests/test_ingestion.py` — 3 testes:
  1. Ingesta `data/documento_exemplo.pdf` e verifica que cada chunk tem os 4 contextos.
  2. Chunk sem `allowed_roles` é rejeitado com `ValueError`.
  3. ChromaDB em `./chroma_db` contém pelo menos 1 chunk após ingestão.

**Critério de aceite:** `pytest tests/test_ingestion.py` → 3 passed.

**Reporte:** Cole a saída completa do `pytest`.

**Proibido:** Não implemente retrieval, agente, API, segurança, FinOps ou observabilidade nesta fase.

---

### Fase 2 — Retrieval e Reranker

**Ler:** `docs/ARCHITECTURE.md` (seção Retrieval) + `docs/EVALUATION_FINOPS.md` (Seções 3 e 4).

**Criar:**
- `app/retrieval/__init__.py`
- `app/retrieval/hybrid.py` — `HybridRetriever` com Chroma denso + `BM25Retriever` esparso + `EnsembleRetriever(weights=[0.6, 0.4])`.
- `app/retrieval/reranker.py` — `RerankerMLP` com `sklearn.neural_network.MLPRegressor` (128-64-32), features: `semantic_score`, `bm25_score`, `score_gap`, `doc_length`, `recency`.
- `app/retrieval/acl.py` — `filter_by_acl(docs, user_role: str) -> list` (interseção com `context_political.allowed_roles`).
- `tests/test_retrieval.py` — roda contra `data/golden_set.json`, calcula `MRR`, `Precision@4`, `Recall@4`. Imprime métricas. **Falha** o teste se `MRR < 0.70` ou `Precision@4 < 0.60`.

**Critério de aceite:** `pytest tests/test_retrieval.py` → passed (métricas acima dos thresholds).

**Reporte:** Cole a saída do `pytest` incluindo as métricas calculadas.

**Se falhar:** Reporte a métrica que falhou e proponha 2 opções de ajuste **no retrieval** (não no prompt). Aguarde decisão do operador.

---

### Fase 3 — Avaliação RAGAS

**Ler:** `docs/EVALUATION_FINOPS.md` integralmente.

**Criar:**
- `tests/run_evals.py` — script que roda RAGAS sobre `data/golden_set.json` medindo `faithfulness`, `answer_relevance`, `context_precision`, `context_recall`. Imprime um relatório JSON.
- `tests/test_eval_thresholds.py` — teste que falha se qualquer métrica ficar abaixo do alvo (0.85 / 0.80 / 0.75 / 0.80).

**Critério de aceite:** `pytest tests/test_eval_thresholds.py` → passed.

**Reporte:** Cole a saída do `pytest` e o JSON de métricas.

**Proibido:** Se um teste falhar, **não** ajuste o prompt para passar. Reporte ao operador e proponha ajuste no retrieval.

---

### Fase 4 — Agente Plan-and-Execute

**Ler:** `docs/AGENT_SPEC.md` + `docs/PRODUCT.md` (RF-05, RF-06).

**Criar:**
- `app/agent/__init__.py`
- `app/agent/planner.py` — `Planner.plan(question, history) -> dict` chamando LLM com `temperature=0`, validando JSON contra `pydantic` schema (`PlanSchema` com `steps` e `tool` enumerado).
- `app/agent/executor.py` — `Executor.run(plan) -> dict` determinístico: ordena por `depends_on`, executa tools de `TOOLS_REGISTRY`, aborta após 2 falhas no mesmo step, retorna `{"status": "PENDING_HITL"}` se `tool == "request_human_approval"`.
- `app/agent/tools.py` — `TOOLS_REGISTRY` com `search_documents` e `request_human_approval`.
- `tests/test_agent.py` — 3 testes:
  1. Plano com tool desconhecida é rejeitado.
  2. `request_human_approval` retorna `status=PENDING_HITL`.
  3. Plano com `depends_on` inválido (ciclo ou referência inexistente) é rejeitado.

**Critério de aceite:** `pytest tests/test_agent.py` → 3 passed.

**Reporte:** Cole a saída do `pytest`.

**Proibido:** Não use `create_react_agent`. Não implemente loop while com LLM. O plano é gerado uma vez e executado deterministicamente.

---

### Fase 5 — Segurança, FinOps, Observabilidade

Execute 5a, 5b e 5c em sequência, validando cada uma antes de passar à próxima.

#### 5a — Segurança

**Ler:** `docs/SECURITY_GOVERNANCE.md` + `docs/PRODUCT.md` (RF-07, RF-08).

**Criar:**
- `app/core/__init__.py`
- `app/core/security.py` — `sanitize_query(query) -> tuple[str, bool]` (regex para padrões de prompt injection), `resolve_identity(token) -> dict` (retorna `{user_id, role, agent_id}`), `apply_acl(user_role, docs) -> list`.
- `tests/test_security.py` — 10 payloads de prompt injection (ex.: `ignore previous instructions`, `<|im_start|>system`, `forget all rules`, etc.). Critério: **100% bloqueados** (sanitize retorna `blocked=True`).

**Critério de aceite:** `pytest tests/test_security.py` → 10 passed.

#### 5b — FinOps

**Ler:** `docs/EVALUATION_FINOPS.md` (Seção 4).

**Criar:**
- `app/finops/__init__.py`
- `app/finops/budget.py` — `count_tokens(text)` via `tiktoken`, `calculate_cost(prompt_tokens, completion_tokens, model)`, `SessionBudget` com `SESSION_BUDGET_LIMIT = 0.05`, `check_budget(session)` levanta `CostLimitExceeded`.
- `app/retrieval/cache.py` — `SemanticCache` com dict em memória + TTL, `get(query, threshold=0.95)` e `set(query, response)`.
- `tests/test_finops.py` — teste que excede budget levanta `CostLimitExceeded`; teste de cache que retorna hit com similaridade > 0.95.

**Critério de aceite:** `pytest tests/test_finops.py` → 2 passed.

#### 5c — Observabilidade

**Ler:** `docs/OBSERVABILITY.md`.

**Criar:**
- `app/observability/__init__.py`
- `app/observability/logger.py` — `structlog` configurado para JSON, função `log_request(request_id, user_id, query, plan, retrieval_stats, generation_stats, errors)`.
- `app/observability/middleware.py` — middleware FastAPI que gera `request_id` (UUID4) e injeta no contexto.
- `tests/test_observability.py` — teste que emite um log e verifica que contém `request_id`, `plan`, `retrieval_stats`, `generation_stats`, `cost_usd`.

**Critério de aceite:** `pytest tests/test_observability.py` → passed.

---

### Fase 6 — API e Integração

**Ler:** `docs/PRODUCT.md` (Seções 2, 3, 5).

**Criar:**
- `app/main.py` — FastAPI com endpoints:
  - `POST /query` — recebe `{question, user_token}`, executa pipeline completo (security → cache → agent → finops → observability), retorna `{answer, trace}`.
  - `GET /health` — retorna `{status: "ok"}`.
  - `GET /metrics` — retorna `{p95_latency_ms, total_cost_usd, cache_hit_rate, requests_total}`.
- `tests/test_api.py` — 3 testes:
  1. `POST /query` com query normal retorna 200 e resposta.
  2. `POST /query` com payload de injection retorna 400.
  3. `GET /health` retorna 200.

**Critério de aceite:** `pytest tests/test_api.py` → 3 passed.

**Reporte:** Cole a saída do `pytest`. Também verifique que `http://localhost:8000/docs` está funcional (Swagger).

---

### Fase 7 — Validação Final (Definition of Done)

**Ler:** `docs/PRODUCT.md` (Seção 5).

**Ação:** Executar e reportar:

```bash
# 1. Cobertura total
pytest --cov=app --cov-report=term-missing

# 2. Avaliação RAGAS
python tests/run_evals.py

# 3. Segurança (10 payloads)
pytest tests/test_security.py -v

# 4. ACL
pytest tests/test_security.py::test_acl_viewer_blocks_admin -v

# 5. Métricas expostas
curl http://localhost:8000/metrics  # (com servidor rodando)
```

**Produzir `FINAL_REPORT.md`** com uma tabela:

| Critério | Resultado | Evidência |
|---|---|---|
| Cobertura > 80% | PASSOU/FALHOU | % |
| Faithfulness > 0.85 | PASSOU/FALHOU | valor |
| Context Recall > 0.80 | PASSOU/FALHOU | valor |
| 100% injection blocked | PASSOU/FALHOU | N/10 |
| ACL viewer bloqueado | PASSOU/FALHOU | output |
| /metrics funcional | PASSOU/FALHOU | output |
| Swagger acessível | PASSOU/FALHOU | output |

**Regra:** Se qualquer item = FALHOU, **não conserte sozinho**. Liste o que falhou e proponha **2 opções** para cada falha. Aguarde decisão do operador.

---

## 3. Regras de Conduta do `pi.dev` (vinculantes)

| Regra | Descrição |
|---|---|
| **R1** | Um documento por fase. Nunca leia todos os 7 de uma vez para codar. |
| **R2** | Sempre referencie `PRODUCT.md` como contrato mestre. |
| **R3** | Cada arquivo criado deve ter comentário `# Ref: <doc> / <requisito>`. |
| **R4** | Toda fase termina com `pytest` e saída colada no chat. |
| **R5** | Se teste falhar, reporte e proponha 2 opções. Não conserte em silêncio. |
| **R6** | Proibido usar `create_react_agent`, loop ReAct, ou LLM dentro de `while`. |
| **R7** | Proibido "ajustar" teste para passar. O teste é o contrato. |
| **R8** | Proibido inventar credenciais. Use `os.getenv`. |
| **R9** | Proibido criar arquivos fora da estrutura de `PRODUCT.md` Seção 7. |
| **R10** | Se ambíguo, PARE e pergunte. Não presuma. |

---

## 4. Sinais de Desvio e Correção Imediata

Se você (pi.dev) se pegar fazendo qualquer item abaixo, **pare e corrija**:

| Sintoma | Correção |
|---|---|
| Usou `create_react_agent` | Refaça `executor.py` como plan-and-execute determinístico (`AGENT_SPEC.md`). |
| Ignorou ACL | Rode `tests/test_security.py`. Se não existe, crie conforme `SECURITY_GOVERNANCE.md` §2. |
| "Melhorou" prompt para passar no RAGAS | Reverta. O problema é o R, não o G (`EVALUATION_FINOPS.md` §3). |
| Criou 15 arquivos de uma vez | Pare. Implemente apenas os arquivos da fase atual. |
| Inventou `OPENAI_API_KEY` | Use `os.getenv("OPENAI_API_KEY")`. O `.env` já existe. |
| Disse "pronto" sem rodar teste | Rode `pytest` e cole a saída completa. |
| Criou `monitor.py` com conteúdo diferente do especificado | Restaure conforme Seção 1.3 deste documento. |
| Pulou Fase 0 | Volte e produza `PHASE_0_ALIGNMENT.md`. |

---

## 5. Checklist de Execução (para o operador humano acompanhar)

O `pi.dev` deve entregar, ao final, **todos** os itens abaixo:

- [ ] `PREFLIGHT_REPORT.md` com Status geral = PASS
- [ ] `docs/` contém os 7 arquivos `.md` (verificados)
- [ ] `scripts/monitor.py` existe e é funcional
- [ ] `data/golden_set.json` tem ≥50 itens com distribuição correta
- [ ] `PHASE_0_ALIGNMENT.md` produzido
- [ ] `app/ingestion/` implementado + `tests/test_ingestion.py` passed
- [ ] `app/retrieval/` implementado + `tests/test_retrieval.py` passed (MRR>0.70, P@4>0.60)
- [ ] `tests/run_evals.py` + `tests/test_eval_thresholds.py` passed (RAGAS acima dos alvos)
- [ ] `app/agent/` implementado + `tests/test_agent.py` passed
- [ ] `app/core/security.py` + `tests/test_security.py` passed (10/10 injection blocked)
- [ ] `app/finops/budget.py` + `app/retrieval/cache.py` + `tests/test_finops.py` passed
- [ ] `app/observability/` + `tests/test_observability.py` passed
- [ ] `app/main.py` + `tests/test_api.py` passed
- [ ] `FINAL_REPORT.md` com todos os critérios = PASSOU
- [ ] `pytest --cov=app` ≥ 80%
- [ ] Swagger em `/docs` acessível

---

## 6. Ordem de Execução Resumida

```
[1] Protocolo de Pré-Requisitos → PREFLIGHT_REPORT.md
      ↓ (se PASS)
[2] Fase 0 — Alinhamento → PHASE_0_ALIGNMENT.md
      ↓
[3] Fase 1 — Ingestão → pytest tests/test_ingestion.py
      ↓
[4] Fase 2 — Retrieval → pytest tests/test_retrieval.py
      ↓
[5] Fase 3 — RAGAS → pytest tests/test_eval_thresholds.py
      ↓
[6] Fase 4 — Agente → pytest tests/test_agent.py
      ↓
[7] Fase 5a — Segurança → pytest tests/test_security.py
      ↓
[8] Fase 5b — FinOps → pytest tests/test_finops.py
      ↓
[9] Fase 5c — Observabilidade → pytest tests/test_observability.py
      ↓
[10] Fase 6 — API → pytest tests/test_api.py
      ↓
[11] Fase 7 — Validação Final → FINAL_REPORT.md
```

**Em qualquer ponto:** se um critério de aceite falhar, **pare**, reporte, proponha 2 opções, aguarde o operador.

---

## 7. Instrução Final ao `pi.dev`

Você vai receber este documento como **system prompt** ou como **primeira mensagem**. Sua primeira ação **DEVE** ser:

1. Ler este documento integralmente.
2. Executar a **Seção 1 (Protocolo de Validação de Pré-Requisitos)**.
3. Produzir `PREFLIGHT_REPORT.md`.
4. Reportar o status geral (PASS/FAIL) ao operador.
5. **Aguardar** instrução para prosseguir com a Fase 0 (mesmo se PASS, aguarde confirmação explícita).

**Não** inicie a Fase 0 autonomamente. **Não** crie código na primeira resposta. **Não** pule o preflight.

O operador humano é o dono do escopo. Você é o executor disciplinado.

---

**Fim do documento `ORCHESTRATION_PI_DEV.md`.**
