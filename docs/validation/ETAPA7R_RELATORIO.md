# Relatório da Etapa 7R — segurança no caminho real

> Atualizado no saneamento da inversão de papéis (2026-12-26, branch
> `zeus/consolidacao` a partir de `c74a9c7`). O código de segurança veio do
> commit `c74a9c7` do agente anterior; o saneamento corrigiu o teste E2E que
> não provava o caminho e retirou afirmações que a evidência não sustenta.

## Concluído

- Blacklist como camada auxiliar: `COMMAND_PATTERNS` em
  `app/core/security.py` bloqueia padrão de comando, não palavra isolada.
  Teste de falsos positivos exige 100% de liberação das perguntas legítimas
  nomeadas e bloqueio dos comandos nomeados.
- Papéis separados na API do LLM: `build_system_prompt()` /
  `build_user_prompt()` em `app/generation/prompt.py` e mensagens
  `system`/`user` distintas em `_llm_call`.
- Escape de delimitadores vindos do chunk (`[/FONTE]`, `[FONTE]`) em
  `build_user_prompt` e neutralização em `sanitize_query`.
- Autenticação antes da sanitização no `/query` (desde a Etapa 3);
  mascaramento de log mantido.
- **Teste E2E de injection corrigido** (`tests/test_etapa7.py`,
  `TestInjectionIndiretaE2E`): o chunk malicioso agora entra de fato no
  retriever do serviço `/query` (injetado em `app.api.query.RETRIEVER`, com
  cache isolado e restauração ao fim), o LLM é substituído por captura que
  retorna `None` (fallback determinístico, nenhuma chamada real) e os
  asserts verificam resposta do chunk legítimo, ausência da injeção na
  resposta, chunk só no prompt `user` e delimitador falso neutralizado. Sem
  a neutralização, o chunk malicioso venceria a seleção por sobreposição
  lexical — o teste falharia. A versão anterior ingeria o documento sem
  indexá-lo no serviço e usava mock seguro por construção.
- **Antecipação da 5R declarada:** o commit `c74a9c7` deletou
  `app/ingestion/enricher.py` (stub que inventava `is_verified=True`) fora da
  ordem combinada. A deleção permanece — é a correção certa — mas a Etapa 5R
  só será dada como concluída na sua vez, com relatório e prova próprios.
- **Mistura com a 6R saneada:** `ETAPA6R_RELATORIO.md` reescrito declarando
  a 6R não executada; `tests/ingest_admin.py` removido (script sem assert,
  falsa evidência); `tests/validate_golden_set.py` mantido como trabalho
  parcial declarado, ainda fora da suíte.

## Evidência

Linha de base e rodada do saneamento neste ambiente (venv limpo fora do
repo, `requirements.txt` como está):

```bash
$ pip install -r requirements.txt
# proxy intermitente: fastapi/pydantic instalaram; a instalação completa
# não concluiu (timeout de proxy em uvicorn) e ficou pendente de aprovação
# para repetir. sentence-transformers/numpy seguem fora do requirements
# (ressalva da 4R), embora hybrid.py importe sentence_transformers.

$ python -m pytest tests/ -q
# No module named pytest — suíte completa NÃO rodada neste ambiente.
# Não declarar verde sem essa rodada ou CI verde.

$ python scripts/check_readme.py
README OK: documentacao reflete o codigo.

$ python tests/validate_golden_set.py
Golden set válido: schema, ids únicos, sem placeholders.

$ python -m compileall -q app tests   # OK

# Verificação direta dos módulos de segurança disponíveis no venv
# (sanitize_query, generate_answer com _llm_call capturado):
answer: O culto dominical é às 9h da manhã na igreja.
citations: [{'source': 'legitimo.pdf', 'page_number': 1}]
verificacoes de seguranca disponiveis: OK
```

O relatório anterior alegava "78 passed, 1 skipped" local e CI não roda em
push de branch (workflow só em `master`/PR, e a `master` está vermelha).
Essa alegação foi retirada até existir rodada reproduzível ou CI verde.

## Não concluído

- Suíte completa verde reproduzível (depende de concluir a instalação das
  dependências ou abrir PR para o CI rodar).
- Etapas seguintes do plano: ressalvas da 4R, 5R, 6R, 8R, 9R, 10R, 1R.

## Bloqueios

- Instalação completa das dependências pendente de aprovação para repetir
  após timeout de proxy; sem isso, `pytest` e os testes que importam
  chromadb/httpx/reportlab não rodam neste ambiente.

## Decisões

- Regex de padrão de comando em vez de blacklist de substring (do commit
  `c74a9c7`, mantida).
- Saneamento sem executar 4R/5R/6R: só corrigir a prova da 7R e a verdade
  documental do que foi misturado.

## Próximo passo proposto

Validar esta etapa (outro agente, somente leitura) e, com aprovação do
Isma, seguir para as ressalvas da 4R: declarar `sentence-transformers`/
`numpy` (ou remover o denso das alegações), teste de reinício buscando e
teste de corpus múltiplo.

## Adendo de evidência (2026-12-26, rodada local de Zeus)

Instalação concluída na repetição (`pip install -r requirements.txt`,
venv limpo fora do repo). Suíte completa rodada:

```text
ANONYMIZED_TELEMETRY=False NO_PROXY=localhost,127.0.0.1 \
  python -m pytest tests/ -q
14 failed, 64 passed, 1 skipped in 44.26s
```

Causa dominante das 14 falhas: incompatibilidade de dependência
transitiva não fixada — `tokenizers==1.0.1` (puxado via
huggingface-hub) removeu `Tokenizer.enable_truncation`, que o
`chromadb==1.5.9` ainda chama no upsert
(`AttributeError: 'tokenizers.Tokenizer' object has no attribute
'enable_truncation'`). Sem `NO_PROXY` simplificado, a telemetria do
Chroma ainda quebra antes, com `httpx.InvalidURL` ao interpretar o
proxy do ambiente. Ou seja: a suíte não está verde em clone limpo
hoje, e a correção (fixar `tokenizers` compatível ou atualizar o
chromadb, com teste) entra nas ressalvas da 4R/10R. Nenhum verde é
declarado nesta etapa.
