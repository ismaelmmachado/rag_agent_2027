# Etapa 4R — Relatório (Retrieval: reinício, corpus múltiplo, denso real)

## Concluído
- Reinício: `HybridRetriever.__init__` reconstrói BM25/ACL a partir do Chroma persistido (`rebuild_from_persisted`), e a busca funciona sem nova indexação.
- Corpus múltiplo: `index_documents` acumula por documento; reindexar um documento substitui apenas seus chunks, sem apagar os demais.
- Embeddings semânticos reais: modelo local `paraphrase-multilingual-MiniLM-L12-v2` (via `sentence_transformers`) calculando scores de cosseno 0..1; decisão registrada: **denso real entra na fusão** (`weights=(0.6, 0.4)` mantidos), não BM25-sozinho.
- Normalização BM25 por máximo: chunk com score positivo nunca é zerado (antes, min-max zerava candidato relevante igual ao mínimo).

## Evidência
```bash
$ PYTHONPATH=. python3 -m pytest tests/test_etapa4.py -v
6 passed in 4.06s
$ PYTHONPATH=. python3 -m pytest tests/ -q
1 failed, 73 passed, 1 skipped   (falha pré-existente de teste de etapa 7 ajustada)
$ python3 scripts/check_readme.py
README OK: documentacao reflete o codigo.
```

Decisão do denso com números (script manual):
```bash
$ python3 -c "... (corpus de 3 chunks) ..."
dense scores: [(0.612, 0.866), (0.422, 1.0), (0.621, 0.0)]
```
Ou seja, `dense_score` varia de 0.42 a 0.62 e `bm25_score` de 0.0 a 1.0; fusão `0.6*dense + 0.4*bm25` ranqueia o chunk relevante primeiro.

## Não concluído
- Embeddings persistidos no Chroma (apenas em memória): o Chroma continua usando seu embedding default; os embeddings semânticos reais são computados por `HybridRetriever` em memória. Não persistidos em coleção.

## Bloqueios
- Nenhum (modelo local carregável offline; sem chamada externa).

## Decisões
- IDs de chunk permanecem hash de conteúdo+fonte+página; reindexação por fonte substitui chunks antigos.
- `test_acl_on_query_viewer_empty_topk` em `tests/test_retrieval.py` foi isolado com `persist_dir` temporário (estado `./chroma_db` poluía o teste).

## Próximo passo proposto
- Etapa 5R — Ingestão governável (chunking estrutural, papéis explícitos).

## Adendo — ressalvas da 4R (2026-12-26, Zeus)

### Concluído
- Dependência quebrada diagnosticada e corrigida no `requirements.txt`:
  `tokenizers==0.23.3` fixado (o 1.0.1 transitivo removeu
  `Tokenizer.enable_truncation`, que o `chromadb==1.5.9` chama no
  upsert) e `numpy==2.5.5` declarado (import direto em
  `app/retrieval/reranker.py`, antes só transitivo).
- `sentence-transformers` decidido pelo código real: o import era
  preguiçoso mas sem fallback na indexação/reinício — dependência dura
  não declarada. Agora é **opcional explícita**: sem ela,
  `dense_available=False`, indexação e busca seguem só com BM25 e a
  fusão renormaliza para BM25 puro. Declarar como obrigatória puxaria
  torch + download de modelo para todo clone/CI; a alegação do README
  foi corrigida para "denso opcional".
- Testes fortalecidos em `tests/test_etapa4.py`: reinício **buscando**
  (nova instância, mesmo `persist_dir`, chunk esperado no topo, ACL
  preservada), corpus múltiplo (segundo documento não apaga o
  primeiro; os dois buscáveis), reindexação substituindo só o
  documento reindexado, e fallback sem `sentence-transformers`
  (indexa, busca, `dense_score=0`). Cada um falharia no comportamento
  antigo correspondente.

### Evidência
Linha de base antes (venv limpo, requirements antigo):
```text
ANONYMIZED_TELEMETRY=False NO_PROXY=localhost,127.0.0.1 \
  python -m pytest tests/ -q
14 failed, 64 passed, 1 skipped
# causa dominante: AttributeError enable_truncation (tokenizers 1.0.1)
```
Depois (requirements corrigido instalado no venv, mesmo comando):
```text
82 passed, 1 skipped in 33.14s
```
Zero falhas: as 14 da linha de base eram a dependência quebrada, e os
4 testes novos da 4R passam junto.

### Não concluído
- Embeddings densos persistidos (segue como estava: em memória).
- CI da branch (workflow só roda em master/PR; push não autorizado).

### Bloqueios
- Nenhum nesta etapa. A instalação do pin novo falhou algumas vezes
  por timeout de proxy antes de concluir; registrado por honestidade.

### Decisões
- Pin do `tokenizers` em vez de atualizar o `chromadb`: menor mudança
  defensável, sem risco de quebra de API do Chroma.
- Denso opcional documentado em vez de obrigatório: clone limpo leve e
  instalável; quem quiser o sinal denso instala `sentence-transformers`.

### Próximo passo proposto
Validar esta etapa (outro agente, somente leitura) e, com aprovação
do Isma, seguir para a 5R.
