# Pendências de Input Humano

> Estado pós-issue #43 (2026-12-31): suíte registrada com **267 passed,
> 1 skipped** em ~13s sem cobertura e cobertura 96% (gateway em 100%). Nenhum item abaixo bloqueia a
> estabilização; todos bloqueiam alguma medição ou decisão posterior.
> Nenhum número dependente deles foi simulado.

## Pendências abertas

| # | Item | O que desbloqueia | Estado |
|---|---|---|---|
| 1 | **Modelo LLM com créditos** | RAGAS completo (answer relevancy, context precision/recall) | Groq gratuito conectado para classe pública; faithfulness medida nos 40 avaliáveis (23/26 = 0,885, issue #6) |
| 2 | **Corpus maior** | Métricas generalizáveis e melhoria de retrieval com meta | Corpus atual: Estatuto da IPI do Brasil + documentos sintéticos de teste; golden set de 55 itens |
| 3 | **Rodada real de métricas em produção** | Custo, latência e orçamento observados em operação | `/metrics` agrega a rodada real e custo por classe; falta operação em produção |

## Já resolvido, não cobrar de novo

- Golden set real de 55 itens, validado em código, com ACL avaliável
  (gs51–gs55, 0 vazamentos) e métricas por chunk reproduzíveis.
- Scripts placeholder de avaliação removidos; RAGAS real segue pendente
  do item 1, declarado, nunca simulado.
- Reranker decidido e removido na Etapa 9R; reavaliação futura exigiria
  corpus rotulado fora do golden set.
- Clone limpo, `.env.example` com `APP_TOKENS` e CI verde provados na
  Etapa 10R.
- Compose fechado por padrão (bind `127.0.0.1`, issue #38); exposição
  pública só por override explícito, decisão de quem opera.
- Primeira execução sem travar no download do modelo (issue #35):
  padrão `auto` sem download, offline forçado ou download com timeout
  por configuração; nada pendente de input humano.
- Cobertura do gateway (issue #41): caminhos de decisão de
  `app/generation/gateway.py` provados com cliente mock, módulo em
  100%; nada pendente de input humano.
- Gateway LLM (issue #12) mergeado; ZDR e limites da conta Groq
  confirmados por Isma em 2026-12-28 (relatório da issue #6).

## Referência

- Critérios de conclusão: [`docs/DEFINICAO_DE_PRONTO.md`](docs/DEFINICAO_DE_PRONTO.md)
- Relatórios e evidências: `docs/validation/`
- Estado das etapas: [`CHECKLIST.md`](CHECKLIST.md)
