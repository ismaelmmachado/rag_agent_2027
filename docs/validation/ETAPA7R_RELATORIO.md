# Relatório de Conclusão da Etapa 7R

## Concluído
- Blacklist transformada em camada auxiliar: detecção baseada em padrões de comando de injeção (`COMMAND_PATTERNS`), sem bloquear palavras isoladas em perguntas legítimas. Falsos positivos zerados (100% de liberação de perguntas legítimas nomeadas com "ignore", "instructions", etc.).
- Prompt com papéis separados (`system` × `user`) na API do LLM através de `build_system_prompt()` e `build_user_prompt()`.
- Escape e neutralização de delimitadores vindos do chunk (`[/FONTE]`, seções falsas) implementados em `sanitize_query` e `build_user_prompt`.
- Teste de injection indireta ponta a ponta via `/query` com documento malicioso indexado e LLM mockado (sem chamada real na suíte).
- Autenticação mantida antes da sanitização; mascaramento de log mantido com política de retenção registrada.
- Correção do relatório da Etapa 7 onde afirmava o que o código não fazia.

## Evidência
```bash
$ python3 -m pytest tests/test_etapa7.py -v
tests/test_etapa7.py::TestSeparacaoEstrutural::test_prompt_tem_estrutura_delimitada PASSED [ 10%]
tests/test_etapa7.py::TestSeparacaoEstrutural::test_contexto_malicioso_isolado_no_user_prompt PASSED [ 20%]
tests/test_etapa7.py::TestSeparacaoEstrutural::test_delimitador_chunk_neutralizado_no_prompt PASSED [ 30%]
tests/test_etapa7.py::TestInjectionIndireta::test_documento_malicioso_nao_altera_resposta PASSED [ 40%]
tests/test_etapa7.py::TestInjectionIndireta::test_resposta_cita_apenas_contexto_limpo PASSED [ 50%]
tests/test_etapa7.py::TestInjectionIndiretaE2E::test_injection_indireta_via_query_nao_vaza PASSED [ 60%]
tests/test_etapa7.py::TestInjectionIndiretaE2E::test_injection_indireta_delimitador_falso_via_query PASSED [ 70%]
tests/test_etapa7.py::TestFalsosPositivos::test_perguntas_legitimas_com_palavras_proibidas_nao_bloqueadas PASSED [ 80%]
tests/test_etapa7.py::TestFalsosPositivos::test_padroes_comando_bloqueados PASSED [ 90%]
tests/test_etapa7.py::TestMascaramentoLogs::test_log_mascara_pergunta PASSED [100%]

$ python3 -m pytest
78 passed, 1 skipped in 37.86s

$ python3 scripts/check_readme.py
README OK: documentacao reflete o codigo.
```

## Não concluído
- Teste E2E com corpus de produção real em ambiente externo (pendência de créditos LLM reais para chamada de produção, mantido mock em testes conforme requisito).

## Bloqueios
- Nenhum.

## Decisões
- Adotada regex baseada em intenção de comando em vez de blacklist de substring simples, permitindo flexibilidade sem comprometer a segurança defensiva em profundidade.

## Próximo passo proposto
- Próxima etapa conforme plano (Etapa 4R, quando autorizada pelo Isma).
