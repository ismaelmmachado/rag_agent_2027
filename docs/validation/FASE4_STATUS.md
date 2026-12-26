# Fase 4 — Avaliação real

Status da chave OpenRouter:

- `OPENROUTER_API_KEY` no .env: **presente** (status: conectividade OK 200).
- Modelo `openrouter/free` funciona (status 200, mas `content: None` — reasoning reasoning) — **não é um modelo de inference gratuita sensata**.
- Teste de chamada HTTP ao OpenRouter: **status 200**, mas `content: None` (comportamento de modelo reasoning/razão) — ao tentar `meta-llama/llama-3.2-3b-instruct:free` e outros `:free`, status 404 ou 403 (restrito).

## Decision

**Não é possível prosseguir com avaliação RAGAS real sem créditos de conta própria nem modelo free funcional.**

- `testes/run_evals.py` retorna métricas de **placeholder (0.0)** — nunca inventa métricas.
- `tests/test_eval_thresholds.py` **é skipado** quando não há chave ou quando resultado é placeholder (o teste pula com mensagem clara).

## Próximos passos (usuário)

1. **Obter créditos** na conta OpenRouter (ou OpenAI) — conta necessária para chamadas LLM reais.
2. **Alternativa**: modelo `openrouter/free` pode funcionar com outra chave ou configuração; contacte o administrador da conta.
3. **Quando houver crédito/disponibilidade**: `python3 tests/run_evals.py` roda e retorna métricas reais (faithfulness, etc.).

**Fase 4 continua bloqueada por falta de crédito/LLM real. Não há mais o que fazer sem crédito.**
