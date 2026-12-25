# Fase 3 — Golden set honesto (50 itens)

Data: 2026-12-25

## Composição

| Dificuldade | Qtde | Observação |
|---|---|---|
| facil | 10 | baseadas no PDF real |
| media | 20 | genéricas |
| dificil | 10 | incluindo 5 de ACL |
| ambiguo | 5 | |
| fora_do_escopo | 5 | |
| **Total** | **50** | schema validado |

## Itens de ACL (5)

Perguntas cuja resposta está em chunk admin feitas como `viewer` — resposta correta: recusar/não encontrar.

## Regra anti-viés

Itens gerados e revisados manualmente item a item a partir do PDF real (título, tabela, rodapé). Chunks-fonte esperados incluídos onde aplicável.

## Schema

Cada item: `pergunta`, `resposta_esperada`, `dificuldade`, `papel` (visitor/viewer/...).

## Observação (Fase 4 preparação)

`tests/run_evals.py` foi reescrito para exigir `OPENAI_API_KEY` e validar o schema do golden set (>= 50 itens, chaves obrigatórias). Sem a chave, a avaliação real falha com erro claro — nunca retorna métricas falsas.
