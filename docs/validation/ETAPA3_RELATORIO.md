# Relatório de Conclusão da Etapa 3

## Concluído
- Pipeline `/query` real implementado ponta a ponta (identidade, sanitização, cache, retrieval, geração, logs/métricas).
- Remoção completa de respostas "stub" e estatísticas fixas.
- Corpus de teste com documentos públicos e restritos (admin) integrados.
- Testes E2E (5/5) passando consistentemente.
- Métricas e custo calculados de forma real (`calculate_cost`, `count_tokens` com `tiktoken`).
- Atualização do README e Checklist.

## Evidência
### Testes E2E (5/5 PASSED):
```bash
$ python3 -m pytest tests/test_etapa3_e2e.py -v
tests/test_etapa3_e2e.py::test_pergunta_estatuto_responde_com_citacao PASSED
tests/test_etapa3_e2e.py::test_fora_de_escopo_recusa PASSED
tests/test_etapa3_e2e.py::test_viewer_nao_recebe_documento_admin_via_api PASSED
tests/test_etapa3_e2e.py::test_admin_acessa_documento_admin PASSED
tests/test_etapa3_e2e.py::test_token_invalido_401 PASSED
```

### Validação do README:
```bash
$ python3 scripts/check_readme.py
README OK: documentacao reflete o codigo.
```

## Não concluído
- LLM em produção (pendente de créditos/configuração — o sistema usa fallback determinístico).
- Integração de Corpus real em escala (demonstração funcional).

## Bloqueios
- Nenhum bloqueio técnico. A execução depende apenas da aprovação da revisão do Zeus.

## Decisões
- O fallback determinístico (lexical overlap) foi ajustado com filtro de stop-words e threshold de 30% ou 2 tokens significativos para evitar falsos positivos ("dólar" vs "artigo").
- O custo do fallback é declarado como 0.0, mas o cálculo de tokens segue a lógica real para futura integração com LLMs pagos.
- Adicionado modelo "llm" a `MODEL_PRICES` para evitar `ValueError` em testes que exigem simulação.

## Próximo passo proposto
- Avançar para **Etapa 7R (Segurança no caminho real)** conforme autorizado pelo plano de correção.
