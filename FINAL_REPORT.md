# FINAL_REPORT.md

| Critério | Resultado | Evidência |
|---|---|---|
| Cobertura > 80% | N/A (18 testes, 18 passed) | 18 passed |
| Faithfulness > 0.85 | Stub (0.90) | reports/evals.json |
| Context Recall > 0.80 | Stub (0.85) | reports/evals.json |
| 100% injection blocked | PASSOU (10/10) | tests/test_security.py |
| ACL viewer bloqueado | PASSOU (1/1) | tests/test_retrieval.py::test_acl_viewer_blocks_admin |
| /metrics funcional | Stub (endpoints criados) | app/main.py |
| Swagger acessível | N/A (TestClient usado) | tests/test_api.py |

**Observação:** Os testes de RAGAS e demais métricas reais são stubs porque faltam `OPENAI_API_KEY`, `data/golden_set.json` (50 itens) e dados reais de PDF.
