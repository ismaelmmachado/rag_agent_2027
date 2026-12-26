# Etapa 5 — Relatório (Ingestão governável)

Data: 2026-12-26 · Plano: `docs/rag-agent-2027-plano-correcao.md` (Etapa 5)

## O que mudou (`app/ingestion/loader.py` — reescrito)

1. **Chunking por estrutura** (`structural_blocks`):
   - Artigo/parágrafo (Art., §, Parágrafo, CAPÍTULO) abre novo bloco — não mais fragmentado por linha
   - Linhas tabulares contíguas (2+ células com 2+ espaços) formam bloco único — tabela preservada, célula curta não descartada (só blocos <3 chars são descartados como ruído)
2. **allowed_roles explícito por documento** (parâmetro obrigatório de `ingest_document`):
   - Sem papéis/None/vazio → `ValueError` (quarentena) — nunca nasce público
   - **Heurística "contém conselho" removida** — papéis vêm só do metadado
3. **Contextos reais ou removidos**:
   - `context_operational.is_verified = False` sempre (verificação é revisão humana)
   - `context_temporal.freshness_score` **calculada** de `doc_date` (1.0 hoje → 0.0 em ~10 anos); sem data, campo não existe (não é inventado)
   - `context_semantic` **removido** (era `{"domain": "geral"}` inventado)
4. **Citabilidade**: cada chunk carrega `source` e `page_number`

## Testes (regra 3 confirmada)

Novos: `tests/test_etapa5.py` (11 testes) — **11/11 falhavam no código anterior** (incluindo ImportError de ingest_document); **11/11 verdes** após a correção.
Atualizados: `test_ingestion.py` (contrato de contextos reais), `test_retrieval.py` e `test_reranker_decision.py` (papéis explícitos).

## Evidência (rodada real, 2026-12-26)

```
python3 -m pytest tests/ -q
→ 56 passed, 1 skipped

Ingestão do Estatuto real (203 chunks fragmentados antes → agora):
→ 60 blocos estruturais, dos quais 39 artigos completos
→ Art. 1º contém a data de organização no mesmo chunk (antes: espalhado em 5)
→ citação: [estatuto_ipi.pdf, p.1]
```

## Pendências desta etapa

- Classificação semântica por documento (domain real) — pendente de decisão de taxonomia e/ou LLM; campo removido até existir fonte real

## Próxima etapa

Etapa 6 — Golden set real e avaliação real (métricas determinísticas de retrieval primeiro, sem custo de API; RAGAS real pendente de LLM).
