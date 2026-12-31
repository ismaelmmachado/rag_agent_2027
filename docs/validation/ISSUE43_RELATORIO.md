# Issue #43 — Suíte completa abaixo de 60s sem enfraquecer assert

Etapa 6 da autoanálise (2026-12-31). Base: `master` 821607e
(258 passed, 1 skipped, cobertura 96,29% de `app/`, gateway 100%).
Branch `issue-43-suite-rapida`, PR #44 (draft desde o início),
contrato intocável em `tests/test_issue43_suite_rapida.py` publicado
antes do código (4 failed, 1 passed na base, pelo motivo certo).

## Concluído

- Medição antes do código (`--durations=40`): 116,37s no total, com
  onze testes concentrando ~97s — todos de medição/guardas que
  reindexam o corpus de avaliação (etapa6, etapa9, issue24,
  avaliação determinística, test_api, issue35). O próximo teste mais
  lento levava 1,27s: não era a suíte inteira lenta, era um custo
  repetido.
- Causa medida, não presumida: `run_retrieval_metrics()` levava
  10,18s; ingestão dos 6 PDFs (65 chunks) 0,28s; 50 retrieves 0,01s;
  `index_documents` de 65 chunks ~5s, duas vezes por medição
  (retriever + admin_retriever). Perfil do upsert: 14,2s de 14,6s
  dentro de `onnxruntime`. A coleção Chroma nascia sem
  `embedding_function`, então cada upsert de documentos rodava o
  modelo ONNX padrão do Chroma — para gravar um vetor que ninguém
  consulta: no caminho real não existe `collection.query`, o Chroma
  é só persistência de documentos/metadados (`get`/`delete`/`upsert`/
  `count`) e a busca é BM25 + denso em memória. Custo puro também na
  subida do serviço (`init_service` indexa o corpus) e um download
  implícito de modelo na primeira indexação, contra o espírito da
  issue #35.
- Correção em `app/retrieval/hybrid.py`: `index_documents` passa
  embeddings explícitos zerados (dimensão 384, a do modelo padrão,
  para coleções persistidas antes da mudança aceitarem o upsert).
  Experimento prévio: upsert dos mesmos 65 documentos 5,05–6,20s →
  0,03–0,07s, inclusive reabrindo coleção antiga.
- Contrato novo (5 testes, contagem 258 → 263): indexar, reindexar e
  reiniciar não chamam a embedding function da coleção (provado com
  função que explode se chamada), com contagem, ACL e reconstrução
  do persistido idênticos; guarda de que o caminho real continua sem
  consultar vetor da coleção — se um dia consultar, o placeholder
  deixa de ser legítimo e o contrato reprova; teto de 8s para
  `run_retrieval_metrics` inteiro (era ~10,2s, agora ~0,5s).
- Nenhum teste apagado, nenhum assert enfraquecido, nenhuma fixture
  compartilhada, nenhum paralelismo: o isolamento por teste ficou
  exatamente como estava. O ganho veio de remover trabalho
  descartado, não de afrouxar verificação.
- README, MANUAL, CHECKLIST e PENDING_INPUTS atualizados para o
  estado real (263 passed, 1 skipped; tempo da suíte registrado).

## Evidência (comando + saída real)

Ambiente: venv local `~/workspace/rag-agent-zeus-venv`, Python 3.12,
`NO_PROXY='*' no_proxy='*'`, sem chamada externa.

Base (master 821607e), antes do código:

```
$ python -m pytest tests/ -q --durations=40
13.97s call  test_etapa6.py::TestMetricasPorChunk::test_comando_unico_reproduz_relatorio_json
12.59s call  test_avaliacao_deterministica.py::test_avaliacao_ignora_llm_presente_no_ambiente
11.54s call  test_issue24.py::TestGuardas::test_metricas_base_intactas
11.11s call  test_etapa9.py::TestGuardas::test_recall_base_e_ambiente_intactos
10.27s setup test_etapa6.py::TestMetricasPorChunk::test_unidade_e_chunk_nao_pagina
 9.57s call  test_etapa9.py::TestGuardas::test_acl_intacta
 7.24s call  test_api.py::test_query_token_valido
258 passed, 1 skipped in 116.37s
```

Contrato na base (vermelho pelo motivo certo):

```
$ python -m pytest tests/test_issue43_suite_rapida.py -q
4 failed, 1 passed in 13.51s
# falham: 3× indexação chamando a embedding function da coleção;
# teto da medição (11,95s > 8s). Passa a guarda collection.query.
```

Depois da correção, suíte completa sem cobertura (uso diário):

```
$ python -m pytest tests/ -q --durations=15
1.74s call  test_etapa6.py::TestMetricasPorChunk::test_comando_unico_reproduz_relatorio_json
0.71s call  test_api.py::test_query_token_valido
0.52s call  test_issue43_suite_rapida.py::TestMedicaoRapida::test_run_retrieval_metrics_abaixo_do_teto
263 passed, 1 skipped in 13.50s
$ python -m pytest tests/ -q        # repetição
263 passed, 1 skipped in 12.98s
```

Com cobertura (mesmo comando do CI):

```
$ python -m pytest tests/ --cov=app --cov-report=term-missing --cov-fail-under=80
app/generation/gateway.py  52  0  100%
TOTAL  755  28  96%
Required test coverage of 80% reached. Total coverage: 96.29%
263 passed, 1 skipped in 33.43s   (repetição: 33.46s)
```

Medição idêntica à da base (nenhum número de qualidade mudou):

```
$ python -m tests.retrieval_metrics
recall_at_k 0.575 | precision_at_k 0.14375 | itens_avaliaveis 40
acl: vazamentos 0, admin_recupera 5/5
recusas: fora_do_escopo 5/5, ambiguos 1/5 (gs41–gs44)
```

```
$ python3 scripts/check_readme.py
README OK: documentacao reflete o codigo.
```

CI verde no commit final do PR #44 (link e run registrados na issue
#43 no fechamento).

## Não concluído

- Nada da etapa ficou aberto. Fora de escopo por decisão registrada
  na issue: paralelismo (pytest-xdist), fixture de corpus
  compartilhada, qualidade de retrieval (#32), corpus maior (#33),
  rodada em produção (#34), VPS/tokens e branch protection.
- O subprocesso do comando único da 6R (1,74s) e a importação do
  Chroma (~1,9s de import) são o piso atual; não vale otimizar sem
  necessidade — a suíte está em ~13s, muito abaixo do teto de 60s.

## Bloqueios

- Nenhum. O limite temido na abertura da etapa — <60s exigir
  enfraquecer isolamento ou assert — não se confirmou: a causa era
  trabalho descartado (embedding ONNX nunca consultado), não
  isolamento. Nenhum assert foi tocado para ganhar tempo.

## Decisões

- Vetor zerado explícito em vez de `embedding_function=None`:
  medido que, no chromadb 1.5.9, `None` significa a função padrão
  (upsert continuou ~5s); embeddings explícitos são o caminho que
  comprovadamente não chama modelo nenhum.
- Dimensão 384 (a do modelo padrão do Chroma) para coleções
  persistidas antes da mudança aceitarem upsert sem migração —
  verificado reabrindo coleção antiga criada com o modelo padrão.
- O placeholder é legítimo só enquanto ninguém consulta o vetor da
  coleção; a guarda `collection.query` no contrato transforma essa
  condição em reprovação automática se o caminho real mudar.
- Teto de tempo no contrato só na medição completa (8s, folgado
  para CI lento), não na suíte inteira: tempo de suíte é aceite
  medido com comando declarado, não assert frágil dependente de
  máquina. A regressão que importa — voltar a pagar ONNX na
  indexação — reprova deterministicamente pela função que explode.

## Próximo passo proposto

- Merge do PR #44 preservando os commits, branch apagada e issue
  #43 encerrada (merge autorizado por Isma nesta etapa, após CI
  verde). Depois, a fila segue nas melhorias já registradas
  (#32–#34), sem etapa nova aberta por esta.
