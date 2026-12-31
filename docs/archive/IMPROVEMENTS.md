> **ARQUIVADO em 2026-12-31 (issue #36).** Documento histórico, não descreve o estado atual: afirmava piloto com stubs, 23/23 testes e pendências já entregues. Estado vigente: README.md, CHECKLIST.md e MANUAL.md.

# Melhorias Propostas — Ampliação da Solução

> Documento que registra as 3 melhorias para ampliar o projeto `rag_agent_2027`.
> Estado atual: piloto estável com stubs (23/23 testes, cobertura 86%).

## Melhoria 1: Modularizar API + requirements.txt + docker-compose.yml

**Status:** Pendente (estrutura mandatória da Seção 7 do PRODUCT.md)

### O que falta hoje
- Tudo em `app/main.py` (pasta `app/api/` vazia)
- `requirements.txt` não existe
- `docker-compose.yml` não existe

### Plano
1. Extrair endpoints em sub-rotas (`app/api/auth.py`, `app/api/query.py`, `app/api/metrics.py`)
2. Versionar dependências em `requirements.txt` (langchain, chromadb, ragas, fastapi, uvicorn, rank-bm25, scikit-learn, pypdf, tiktoken, structlog, pytest-cov)
3. Criar `docker-compose.yml` para subir o stack com um comando

### Resultado esperado
Código mais organizável, ambiente reproduzível em qualquer máquina, Swagger documentado por rota.

---

## Melhoria 2: RAGAS reais + Golden Set 50 itens

**Status:** Pendente (bloqueado por inputs quentes: chave API + dados reais)

### O que falta hoje
- `tests/run_evals.py` retorna métricas fixas (stub) — não calcula com LLM
- `data/golden_set.json` tem 1 item (deve ter 50)

### Plano
1. Fornecer golden set real: 10 facil, 20 media, 10 dificil, 5 ambiguo, 5 fora_do_escopo
2. Rodar RAGAS real: faithfulness > 0.85, answer_relevance > 0.80, context_precision > 0.75, context_recall > 0.80
3. Substituir stub de `run_evals.py` por avaliação real com LLM (`OPENAI_API_KEY`)

### Resultado esperado
Critério 2 da Definition of Done ✅; métricas confiáveis em `reports/evals.json`.

---

## Melhoria 3: monitor funcional + verificação do Swagger

**Status:** Pendente

### O que falta hoje
- `scripts/monitor.py` retorna métricas zeros (não lê `LOG_DIR` real)
- Swagger (`/docs`, `/openapi.json`) não verificado por teste

### Plano
1. Implementar leitura real de logs em `scripts/monitor.py` (métricas de `LOG_DIR` vs `baseline.json`)
2. Adicionar teste que valida `GET /openapi.json` expõe os endpoints esperados
3. Verificar `GET /docs` renderiza Swagger UI com servidor rodando

### Resultado esperado
Critérios 5 e 6 da Definition of Done ✅ de forma verificada.

---

## Referências
- PRODUCT.md Seção 5 (Definition of Done) e Seção 7 (estrutura mandatória)
- ORCHESTRATION_PI_DEV.md Fase 7 (validação final)
