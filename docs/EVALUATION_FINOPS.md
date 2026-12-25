
---

## Documento 6: `EVALUATION_FINOPS.md`

```markdown
# EVALUATION_FINOPS.md

## 1. Golden Set
- Arquivo `data/golden_set.json` com 50 pares `pergunta`, `resposta_esperada`, `dificuldade`.
- Cobertura obrigatória: 10 fáceis, 20 médios, 10 difíceis, 5 ambíguos, 5 fora do escopo (devem retornar "não sei").

## 2. Métricas RAGAS (Obrigatórias)
Executar via script `tests/run_evals.py`:
- `faithfulness` (alvo > 0.85)
- `answer_relevance` (alvo > 0.80)
- `context_precision` (alvo > 0.75)
- `context_recall` (alvo > 0.80)

## 3. Métricas de Retrieval
- `MRR` (Mean Reciprocal Rank) > 0.70
- `Precision@4` > 0.60

## 4. FinOps (Controle de Custo)
- Toda chamada LLM calcula `cost = (prompt_tokens * price_in) + (completion_tokens * price_out)`.
- `SESSION_BUDGET_LIMIT = 0.05 USD`. Se exceder, a requisição é abortada com `429 Cost Limit Exceeded`.
- **Semantic Cache:** Se similaridade > 0.95 com query anterior, `cost = 0`.
- **Model Tiering:** Usar `gpt-4o-mini` por padrão. Se `confidence_score < 0.6`, fazer retry com `gpt-4o`.
semantic cache: interceptar queries com similaridade > 0.95 e retornar resposta em cache sem chamar LLM (custo = 0).
