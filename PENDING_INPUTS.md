# Pendências de Input Humano

> Estado pós-issue #12 (2026-12-28): suíte registrada com **170 passed,
> 1 skipped** e cobertura 91%. Nenhum item abaixo bloqueia a
> estabilização; todos bloqueiam alguma medição ou decisão posterior.
> Nenhum número dependente deles foi simulado.

## Pendências abertas

| # | Item | O que desbloqueia | Estado |
|---|---|---|---|
| 1 | **Modelo LLM com créditos** | Faithfulness/RAGAS completo em amostra maior | Groq gratuito conectado para classe pública; medição inicial feita (ambíguos 5/5, faithfulness 7/10 amostra) |
| 2 | **Corpus maior** | Métricas generalizáveis e melhoria de retrieval com meta | Corpus atual: Estatuto da IPI do Brasil + documentos sintéticos de teste; golden set de 55 itens |
| 3 | **Rodada real de métricas em produção** | Custo, latência e orçamento observados em operação | `/metrics` agrega a rodada real e custo por classe; falta operação em produção |
| 4 | **ZDR e limites da conta Groq** | Garantia contratual completa do tier gratuito | Gateway implementado e medido; falta Isma confirmar Zero Data Retention e limites diários no console |

## Já resolvido, não cobrar de novo

- Golden set real de 55 itens, validado em código, com ACL avaliável
  (gs51–gs55, 0 vazamentos) e métricas por chunk reproduzíveis.
- Scripts placeholder de avaliação removidos; RAGAS real segue pendente
  do item 1, declarado, nunca simulado.
- Reranker decidido e removido na Etapa 9R; reavaliação futura exigiria
  corpus rotulado fora do golden set.
- Clone limpo, `.env.example` com `APP_TOKENS` e CI verde provados na
  Etapa 10R.

## Referência

- Critérios de conclusão: [`docs/DEFINICAO_DE_PRONTO.md`](docs/DEFINICAO_DE_PRONTO.md)
- Relatórios e evidências: `docs/validation/`
- Estado das etapas: [`CHECKLIST.md`](CHECKLIST.md)
