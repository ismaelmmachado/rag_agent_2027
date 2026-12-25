
---

## Como o Agente Construtor Deve Proceder (Ordem de Execução)

1.  **Ler `PRODUCT.md`** inteiramente. Não pular seções.
2.  **Criar a estrutura de diretórios** conforme Seção 7.
3.  **Implementar `DATA_MODEL.md`** primeiro (o enriquecimento de chunks é a base de tudo).
4.  **Implementar Ingestão + ChromaDB** garantindo os 4 contextos.
5.  **Implementar Retrieval Híbrido + Reranker MLP** (sem agente ainda). Validar com `golden_set.json`.
6.  **Implementar Avaliação (RAGAS)** e rodar para garantir que o retrieval passa nos thresholds.
7.  **Implementar Plan-and-Execute Agent** com as ferramentas `search_documents` e `request_human_approval`.
8.  **Implementar Camada de Segurança** (ACL + Sanitização) e testar com casos maliciosos.
9.  **Implementar FinOps** (contador de tokens, budget, semantic cache) e verificar cortes de custo.
10. **Implementar Observabilidade** (structlog + middleware FastAPI) e validar os logs.
11. **Rodar suite de testes** (`pytest`) e avaliação final (`tests/run_evals.py`). Só entregar se todos os critérios de aceite (PRODUCT.md Seção 5) forem atingidos.

**Fim da Especificação.**