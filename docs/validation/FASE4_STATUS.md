# Fase 4 — Status (OpenRouter)

Data: 2026-12-26

## OPENROUTER_API_KEY

- O pacote `openrouter` (1.3.355) está instalado.
- `tests/run_evals.py` agora aceita `OPENROUTER_API_KEY` **ou** `OPENAI_API_KEY` no `.env`.
- A avaliação real exige chave válida com créditos. Sem ela, o script valida schema e grava placeholders com 0.0 — **nunca inventa métricas**.

## Distribuição validada (50 itens)

- facil: 10, media: 20, dificil: 10, ambiguo: 5, fora_do_escopo: 5 ✅
- Schema de todos os itens validado ✅

## Próximo passo

Fornecer `OPENROUTER_API_KEY` válida (com créditos) no `.env` e rodar `python3 tests/run_evals.py`.
