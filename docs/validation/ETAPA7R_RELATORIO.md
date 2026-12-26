# Relatório de Conclusão da Etapa 7R

## Concluído
- Blacklist transformada em camada auxiliar com taxa de falsos positivos validada a 100% de liberação das perguntas legítimas nomeadas.
- Prompt com papéis separados (system × user) na API do LLM e escape/neutralização de delimitadores vindos do chunk (`[/FONTE]`, seções falsas).
- Teste de injection indireta ponta a ponta via `/query` com LLM mockado (sem chamada real na suíte).
- Autenticação antes da sanitização e mascaramento de log mantido com política registrada.
- Relatório da Etapa 7 corrigido onde afirmava o que o código não fazia.

## Evidência
```bash
$ python3 -m pytest tests/test_etapa7.py -v
tests/test_etapa7.py::TestSeparacaoEstrutural::test_prompt_tem_estrutura_delimitada PASSED
tests/test_etapa7.py::TestSeparacaoEstrutural::test_contexto_malicioso_isolado_no_prompt PASSED
tests/test_etapa7.py::TestInjectionIndireta::test_documento_malicioso_nao_altera_resposta PASSED
tests/test_etapa7.py::TestInjectionIndireta::test_resposta_cita_apenas_contexto_limpo PASSED
tests/test_etapa7.py::TestFalsosPositivos::test_perguntas_legitimas_com_palavras_proibidas_nao_bloqueadas PASSED
tests/test_etapa7.py::TestMascaramentoLogs::test_log_mascara_pergunta PASSED
6 passed in 7.31s
```

```bash
$ python3 scripts/check_readme.py
README OK: documentacao reflete o codigo.
```

## Não concluído
- Teste E2E de injection indireta via `/query` com documento malicioso real indexado em corpus de produção ainda depende de corpus maior (pendência humana).

## Bloqueios
- Nenhum.

## Decisões
- Blacklist permanece como camada auxiliar (não como barreira única).
- O LLM mockado em teste usa preço tabelado em `MODEL_PRICES` para evitar falha alta em custo zero silencioso.

## Próximo passo proposto
- Etapa 4R (Retrieval: reinício, corpus múltiplo e denso).
