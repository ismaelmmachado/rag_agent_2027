# Issue #6 — Faithfulness com LLM real, amostra completa

## Concluído

- Medição real em 2026-12-28 sobre os **40 itens avaliáveis** do
  golden set (viewer, com chunk esperado; gs01–gs40), substituindo
  a amostra de 10 da issue #12. Script reproduzível:
  `tests/faithfulness_metrics.py` (cliente injetável; testes em
  `tests/test_issue6.py` rodam com mock, sem rede).
- Ambiente declarado: retrieval BM25 (`dense_enabled=False`, k=4),
  gerador `openai/gpt-oss-20b`, juiz `openai/gpt-oss-120b`, só
  classe pública (Estatuto da IPI do Brasil) enviada ao provedor,
  chave no cofre via conector, nunca lida.
- Categorias separadas por desenho: recusa do gerador não vai ao
  juiz e não conta como infidelidade; veredito ilegível não conta
  como sustentada; fallback local teria categoria própria (não
  ocorreu na amostra final).

## Evidência

| Categoria | Itens | IDs |
|---|---:|---|
| Sustentada | 23 | gs02, gs04, gs05, gs07–gs10, gs14–gs16, gs18–gs20, gs22–gs24, gs26, gs27, gs29–gs31, gs35, gs36 |
| Não sustentada | 3 | gs12, gs21, gs37 |
| Recusa do gerador | 9 | gs01, gs06, gs11, gs13, gs17, gs25, gs28, gs34, gs39 |
| Veredito ilegível | 5 | gs03, gs32, gs33, gs38, gs40 |

- **Faithfulness entre julgadas: 23/26 = 0,885.** Sobre os 40
  itens: 57,5% sustentadas, 7,5% não sustentadas, 22,5% recusas
  (retrieval fraco, coerente com recall@4 0,575) e 12,5%
  ilegíveis.
- Vereditos ilegíveis são majoritariamente JSON truncado do juiz
  (gs03, gs32, gs33) ou conteúdo vazio (gs38, gs40); os textos
  brutos de gs03/gs33 sugeriam "não sustentada", mas não foram
  contados como tal nem como sustentada.
- Chamadas desta rodada: 43 gerador + 33 juiz, incluindo
  retomadas após conteúdo vazio do juiz (gs26) e uma resposta
  rejeitada pela defesa de injection que caiu em fallback local
  (gs27, remedida). Tokens: ~30,6 mil gerador, ~21,6 mil juiz.
  Throttle respeitando 10 req/min e 8.000 TPM por modelo; nenhum
  429. Restante ao fim pelos headers: 36 req gerador, 57 juiz.
- Conta Groq confirmada por Isma em 2026-12-28 (prints do
  console): Zero Data Retention global **Enabled** (Inference
  APIs ZDR Enabled) e limites de `gpt-oss-20b`/`gpt-oss-120b`:
  10 req/min, 100 req/dia, 8K tokens/min, 200K tokens/dia cada.
  Pendência de confirmação encerrada.

## Não concluído

- RAGAS completo (answer relevancy, context precision/recall com
  juiz) não foi rodado; o medido é faithfulness por juiz LLM.
- Juiz da mesma família do gerador: viés declarado, número
  indicativo. Recusas (9/40) apontam retrieval, não geração.

## Bloqueios

- Nenhum. Merge só com ok de Isma; encerramento da #6 proposto,
  não executado.

## Decisões

- Amostra completa dos 40 avaliáveis em vez de ampliar de 10 para
  20: cabia na cota do dia com margem e fecha o critério de
  "amostra maior" sem espalhar em dias.
- Recusa não julgada: economiza cota e não mistura retrieval com
  faithfulness.

## Próximo passo proposto

- Merge com ok de Isma e encerramento da issue #6 com estes
  números; melhoria seguinte natural é retrieval (recall 0,575),
  não geração.
