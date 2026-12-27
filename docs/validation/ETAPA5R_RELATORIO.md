# Etapa 5R — Relatório (fechar o enricher)

Data: 2026-12-26 · Executor: Zeus (inversão autorizada por Isma) ·
Branch: `zeus/consolidacao` · Plano: Etapa 5R — nenhum caminho de código
inventa contexto ou verificação.

## Concluído

- `app/ingestion/enricher.py` ausente do repo (deletado em `c74a9c7`,
  antecipação declarada no saneamento da 7R; a 5R fecha agora com prova
  própria). Nenhum import ou referência viva a `enrich_chunk` em `app/`.
- Contextos dos chunks vêm só do loader (`app/ingestion/loader.py`):
  político = `allowed_roles` explícito obrigatório (sem papéis →
  `ValueError`, quarentena); operacional = `is_verified=False` sempre
  (verificação é revisão humana, nada nasce verificado); temporal =
  `freshness_score` calculado de `doc_date`, ausente sem data. Sem
  `context_semantic`/`domain` — o stub inventava `{"domain": "geral"}`,
  `freshness_score=1.0` fixo e `is_verified=True`.
- Correção desta etapa: `_freshness` agora tem clamp 0..1 — data futura
  gerava freshness > 1.0 (confiança inventada).
- README: linha de ingestão corrigida (chunking estrutural, papéis
  explícitos, contextos reais, sem semântico inventado). O relatório
  anterior desta etapa era reciclado da Etapa 5 e afirmava a deleção do
  enricher quando ele ainda existia em `b9818ef`; substituído por este.

## Evidência

```text
$ ls app/ingestion/
__init__.py  loader.py

$ grep -rn "enrich_chunk" app/ --include="*.py"
(sem ocorrências; a única menção a is_verified=True em app/ é a
docstring do loader afirmando que nada nasce verificado)

$ ANONYMIZED_TELEMETRY=False NO_PROXY=localhost,127.0.0.1 \
    python -m pytest tests/ -q
85 passed, 1 skipped in 28.99s

$ python scripts/check_readme.py
README OK: documentacao reflete o codigo.
```

Testes que guardam o contrato: `tests/test_etapa5.py` (papéis
explícitos, nada nasce verificado, freshness calculada/ausente sem data,
chunking estrutural, citabilidade) + 3 novos nesta etapa (freshness de
data futura limitada a 1.0, ausência de `context_semantic`/`domain`,
contrato exato de campos do chunk com proveniência real) e
`tests/test_coverage.py::test_enricher_stub_removido`.

## Não concluído

- Classificação semântica por documento (domain real): campo ausente até
  existir fonte real (taxonomia decidida e/ou LLM) — ausência declarada,
  não invenção.
- README/CHECKLIST/PENDING_INPUTS ainda têm trechos de estado antigos de
  outras etapas (ex.: contagem "30 passed"); a reconciliação completa é
  da Etapa 1R. Nesta etapa só a linha de ingestão foi corrigida.

## Bloqueios

Nenhum.

## Decisões

- Remoção do enricher mantida em vez de reescrevê-lo: nenhum caminho o
  invocava e os contextos reais já nascem no loader.
- Freshness com clamp em vez de rejeitar data futura: `doc_date` é
  metadado de quem ingere; limitar a 1.0 preserva a ingestão sem
  inventar confiança acima do máximo.

## Próximo passo proposto

Validação desta etapa pelo outro agente (somente leitura) e, com
aprovação de Isma, Etapa 6R: validador do golden set em teste, métricas
por chunk com errata, ACL avaliável, remoção dos scripts placeholder.
