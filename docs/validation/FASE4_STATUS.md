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


## Teste final (2026-12-26): modelos reasoning free com max_tokens=500

Testado aumento de max_tokens (500) nos modelos reasoning free (`liquid/lfm-3-1.7b:free`, `nvidia/nemotron-3.5-lightning:free`, `openrouter/free`): **todos continuam retornando `content: None`**. Demais modelos `:free` retornam 429 (rate limit da cota diária esgotada).

**Veredito final da Fase 4: sem créditos pagos, não há caminho via OpenRouter free.** A avaliação RAGAS real requer: (a) créditos pagos no OpenRouter/OpenAI, ou (b) um LLM local (ex.: Ollama com modelo small), ou (c) aguardar reset da cota diária free e retestar.
