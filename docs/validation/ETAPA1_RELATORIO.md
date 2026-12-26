# Etapa 1 — Relatório (Verdade documental e limpeza)

Data: 2026-12-26 · Plano: `docs/rag-agent-2027-plano-correcao.md`

## O que mudou

1. **Limpeza de versionamento**: 28 arquivos `.pyc`/`__pycache__` removidos do index. `.gitignore` já cobria (regra preexistente); arquivos entraram antes da regra e foram removidos com `git rm --cached`. Contagem versionada: 80 arquivos.
2. **README reescrito** com estado real: título "Protótipo de Arquitetura RAG Governável"; banner de status ("caminho principal ainda não ligado; nenhuma métrica de RAGAS medida com dados reais"); tabela "Estado real do código" componente a componente com o que é implementado/testado e o que é stub; contagens apontando para a rodada única de referência.
3. **FINAL_REPORT.md arquivado** → `docs/validation/ARCHIVE_FINAL_REPORT_2026-12-25.md` (com nota de por que foi arquivado: contagens desatualizadas e métricas stub apresentadas como resultado).
4. **Contagens unificadas** em `docs/validation/BASELINE_2026-12-26.md` — rodada única de referência.

## Arquivos tocados

- Removidos do versionamento: 28 × `.pyc` (index)
- `README.md` (reescrito)
- `FINAL_REPORT.md` → `docs/validation/ARCHIVE_FINAL_REPORT_2026-12-25.md`
- `docs/validation/BASELINE_2026-12-26.md` (novo)
- `docs/rag-agent-2027-plano-correcao.md` (novo — o próprio plano, agora versionado)
- Commit: `0ecb7df`

## Evidência (rodada real, 2026-12-26)

```
python3 -m pytest tests/ --cov=app --cov-report=term -q
→ 30 passed, 1 skipped
→ TOTAL 271 stmts, 40 miss, 85% cobertura

python3 -c "from app.ingestion.loader import load_pdf; print(len(load_pdf('data/documento_exemplo.pdf')))"
→ 35 chunks

python3 scripts/check_readme.py
→ README OK
```

## Critério de aceite da etapa

Busca por "faithfulness"/"recall"/"validado"/"concluído" nos documentos só encontra afirmações com evidência linkada ou ressalva explícita — **ATENDIDO**: README reescrito sem alegações sem evidência; FINAL_REPORT arquivado com ressalva; contagens unificadas no baseline.

## O que continua pendente (próximas etapas do plano)

- **Etapa 2** — Identidade e autorização reais (padrão negar; `resolve_identity` hoje aceita qualquer token)
- Etapas 3–10 conforme o plano (fatia vertical /query, retrieval real, ingestão governável, golden set real, segurança em profundidade, FinOps real, decisão do reranker, CI)
- Conforme a regra 5 do plano: **aguardando aprovação do Isma antes da Etapa 2**
