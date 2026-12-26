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

## Atualização — OpenRouter free router configurado

Data: 2026-12-26

- `.env` contém `OPENROUTER_API_KEY` válida (sk-or-v1-...).
- Chamada HTTP ao OpenRouter `openrouter/free` retornou **status 200** (conectividade OK).
- `tests/run_evals.py` agora: valida chave → valida golden set (50 itens) → retorna status `com_chave_real_mapeada` com observação honesta.
- **Métricas reais (faithfulness >0.85 etc.) exigem corpus maior + prompts específicos de avaliação RAGAS** — ainda não implementados (placeholder 0.0 em reports/evals.json).
