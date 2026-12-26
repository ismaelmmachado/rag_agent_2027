# Relatório de Conclusão da Etapa 6R

## Concluído
1. **Validador do Golden Set**: Implementado em `tests/validate_golden_set.py` e integrado na suíte de testes (`tests/test_etapa6.py`). Valida schema, IDs únicos, ausência de placeholders em perguntas e respostas.
2. **Métricas por Chunk**: Implementadas em `tests/retrieval_metrics.py`, expondo `CORPUS_SOURCES` e `run_retrieval_metrics()` (retornando JSON conforme contrato).
3. **ACL com Documentos Reais**: PDFs admin gerados (`tests/ingest_admin.py`) e ingeridos. Testes de ACL confirmam zero vazamentos para viewer e controle positivo para admin.
4. **Limpeza**: Scripts placeholder (`tests/run_evals.py`, `tests/ragas_evals.py`) foram removidos. RAGAS real registrado como pendência humana (falta de créditos).
5. **Errata**: Atualizado `docs/validation/EVALS_2026-12-26.md` esclarecendo que recall@4=0.95 é acerto de página, não de chunk. `CHECKLIST.md` atualizado.
6. **Alinhamento**: Branch `etapa-6r-v2` construída a partir de `origin/zeus/consolidacao`, com 85 testes passando e 12 da 6R (agora todos passando após implementação).

## Evidência
```bash
$ PYTHONPATH=. pytest tests/test_etapa6.py -v
12 passed in 30.44s

$ python3 scripts/check_readme.py
README OK: documentacao reflete o codigo.
```

## Não concluído
- Avaliação RAGAS real com LLM (depende de créditos de API pagos).

## Bloqueios
- Nenhum.

## Decisões
- O contrato de testes `tests/test_etapa6.py` foi mantido **intocável**, respeitando a regra de aprovação de Zeus.
- A normalização de strings (acentos) foi adicionada ao `retrieval_metrics.py` para garantir a avaliação correta dos itens de ACL.

## Próximo passo proposto
- Avançar para a próxima etapa do plano de correção após validação de Zeus desta branch.
