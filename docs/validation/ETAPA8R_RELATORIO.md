# Etapa 8R — Orçamento e métricas reais no servidor

Issue #14 · PR #15 · branch `etapa-8r` · 2026-12-27

## Concluído

1. **Orçamento no servidor.** Custo acumulado por usuário no servidor
   (`SessionBudget`/`budget_service`), teto de `SESSION_BUDGET_LIMIT`,
   header `X-Session-Cost` do cliente ignorado como fonte de verdade e
   bloqueio 429 antes de cache, retrieval e geração.
2. **Custo dos tokens reais.** `cost_usd` do log igual a
   `calculate_cost(prompt_tokens, completion_tokens, modelo)` da
   requisição; `total_cost_usd` de `/metrics` soma os mesmos valores.
3. **Preço genérico removido.** `"llm"` fora de `MODEL_PRICES`; modelo
   desconhecido falha alto. Recusas locais e fallback determinístico
   seguem a 0,0 declarados.
4. **Classe e rota no log de auditoria.** Classe de sensibilidade por
   documento/chunk (`publica` | `interna` | `sensivel`), distinta de
   `allowed_roles`, em `context_political.data_class`; cada geração
   registra `data_class`, `route` e `provider` reais em
   `generation_stats`, sem conteúdo sensível.
5. **`/metrics` por classe.** Snapshot expõe `cost_by_data_class`
   agregando o custo real registrado por requisição.
6. Regressão de `tests/test_finops.py` (nova assinatura de
   `check_budget`) corrigida sem enfraquecer comportamento.

Execução: bloqueantes 1–3 e regressão pelo outro agente
(`a2ee646`, `3c8d5c4`); bloqueantes 4–5 por Zeus, com antecipação
autorizada por Isma em 2026-12-27 (`de815e1`, `f612e1d`, correção
`1dfd415`). Validação final somente leitura pelo outro agente e
merge só com aprovação de Isma.

## Evidência

Comando do CI rodado localmente sobre a árvore final:

```bash
python -m pytest tests/ --cov=app --cov-report=term --cov-fail-under=80 -q
# 105 passed, 1 skipped · cobertura total 86,64%
python3 scripts/check_readme.py
# README OK
```

Contrato da etapa (`tests/test_etapa8.py`, intocado byte a byte —
md5 `bd88e99337aa919991fb3de4d083596a` antes e depois): 8 passed.
Na abertura eram 6 vermelhos pelo motivo certo e 2 guardas verdes;
no checkpoint 2/6, 6 passed/2 failed com suíte 99/2/1.

Exemplo real de log de auditoria (geração local, corpus público):

```json
"generation_stats": {"model": "recusa-sem-relevancia",
  "prompt_tokens": 323, "completion_tokens": 10, "cost_usd": 0.0,
  "data_class": "publica", "route": "local", "provider": "local"}
```

## Não concluído

- Gateway/LLM de verdade não foi conectado (fora de escopo; desenho
  e decisão próprios a partir da política da issue #12). A rota
  registrada é a que aconteceu: local para determinístico/recusa/
  cache, gateway/externa para modelo externo quando configurado.
- Allowlist por classe com falha fechada ainda não existe: o log
  registra classe/rota/provedor para provar conformidade, mas nada
  impede hoje uma rota fora da política se um LLM for configurado.
  É pré-requisito da conexão LLM, não desta etapa.
- Rodada real de métricas em produção segue input humano.

## Bloqueios

Nenhum para esta etapa. Modelo LLM com créditos e corpus maior
seguem pendências humanas fora da fila (faithfulness/RAGAS real).

## Decisões

- **Documento sem classe explícita assume a mais restritiva**
  (`sensivel`), nunca a mais permissiva; classe inválida na ingestão
  falha alto. Alternativa de quarentena foi descartada porque o
  corpus atual já ingere sem classe em vários caminhos e a regra
  restritiva é segura sem quebrar a ingestão existente.
- **Classe da requisição** = a mais restritiva entre os chunks
  usados; sem chunk (recusa sem contexto) ou resposta de cache,
  `sensivel` — a classe original é desconhecida e nunca é rebaixada
  em silêncio.
- **Corpus de demonstração com classe declarada:** Estatuto da IPI
  `publica` (documento público), documento admin sintético
  `interna`. Nenhuma classe inventada sem declaração no código.
- `data_class` vive em `context_political`, ao lado de
  `allowed_roles` mas distinta dele, preservando o contrato exato
  de campos do chunk da Etapa 5R sem tocar teste de Zeus.

## Próximo passo proposto

Validação somente leitura pelo outro agente sobre o PR #15; com
veredito e aprovação de Isma, merge na master preservando commits.
Fila: 9R (reranker: prova de ganho ou remoção) → 10R → 1R.
