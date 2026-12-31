# Primeira execução sem travar no download do modelo — issue #35 (2026-12-31)

Base: `master` em `3710c88`. Branch: `issue-35-primeira-execucao-offline`,
PR #40. Contrato publicado antes do código em `85aaae6`
(`tests/test_issue35_primeira_execucao.py`, 12 testes), falhando na base
com 12 failed pelos motivos certos. Autorização de Isma: executar o
conjunto das melhorias e mergear após CI verde; esta etapa é só a #35.

## Concluído

- **Modo explícito por configuração** (`66562f3`):
  `RAG_RETRIEVAL_MODE=bm25|auto|dense` em `app/retrieval/hybrid.py`,
  com padrão seguro `auto` — o denso só é usado se o modelo já estiver
  no cache local (`local_files_only=True`); clone limpo sem cache não
  baixa nada e a primeira pergunta responde só com BM25.
- **`bm25` força offline**: nunca importa nem carrega o modelo.
  **`dense` permite o download controlado**: carregamento em thread
  daemon com timeout declarado `RAG_EMBED_TIMEOUT_S` (padrão 60s);
  estouro, ausência de rede ou de dependência cai para BM25 com motivo
  declarado nomeando a causa e `RAG_RETRIEVAL_MODE=bm25` — nunca trava
  indefinidamente nem quebra indexação/reinício.
- **Comportamento denso preservado** com cache presente (`auto`) ou
  download concluído (`dense`): mesma fusão e mesmos pesos de antes.
- **Ambiente declarado**: `HybridRetriever.retrieval_status()` (modo,
  `dense_available`, modelo, timeout, detalhe) e `GET /health`
  declarando o modo configurado sem carregar modelo, com o estado
  efetivo do serviço em `retrieval.servico` quando já inicializado
  (`08ec86d` corrige a sobrescrita do modo configurado pelo efetivo,
  defeito que só a suíte completa pegou). A avaliação continua fixando
  BM25 (`dense_enabled=False` vence o ambiente): BM25 segue a linha de
  base oficial e o número medido não muda.
- **Configuração declarada**: `.env.example` com
  `RAG_RETRIEVAL_MODE=auto` e `RAG_EMBED_TIMEOUT_S=60`;
  `docker-compose.yml` repassa as duas com os mesmos padrões.
- **Documentação no estado real** (`5d90c2c`): README e MANUAL
  documentam primeira execução, os três modos, timeout e fallback
  (MANUAL ganha tabela de modos e linha de problema comum); CHECKLIST
  registra a issue #35; PENDING_INPUTS registra o resolvido; contagem
  única de suíte 216 passed, 1 skipped e cobertura 94% nos quatro
  documentos.
- **Contrato anterior atualizado, declarado**: `tests/test_etapa1.py`
  troca o pin `204 passed` por `216 passed`, mantendo a asserção.
  Nenhum assert enfraquecido; o contrato desta etapa não foi alterado
  depois de publicado.
- **Isolamento da suíte**: `tests/conftest.py` apaga
  `RAG_RETRIEVAL_MODE`/`RAG_EMBED_TIMEOUT_S` do ambiente de quem roda,
  para a suíte nunca depender de configuração local nem baixar modelo.

## Evidência

Ambiente local declarado: venv `~/workspace/rag-agent-zeus-venv`
(Python 3.12.3, sem `sentence-transformers` instalado), `NO_PROXY`
definido, nenhum modelo baixado em nenhum teste (o contrato injeta
`sentence_transformers` falso: sem cache, sem rede, travado por 5s,
explodindo se carregado).

- Linha de base `3710c88` reproduzida antes de codar:
  `python -m pytest tests/ -q` → **204 passed, 1 skipped**.
- Contrato na base: `python -m pytest
  tests/test_issue35_primeira_execucao.py -q` → **12 failed** (ex.:
  com BM25 forçado o código da base tenta carregar o modelo; não
  existe `retrieval_mode`/status declarado; docs/config sem os modos).
- Após a implementação (`66562f3`): contrato **11 passed, 1 failed**
  (só documentação); vizinhos etapa4, avaliação determinística,
  retrieval, api, middleware e compose seguro → **34 passed**.
- Suíte completa final: `python -m pytest tests/ --cov=app
  --cov-fail-under=80 -q` → **216 passed, 1 skipped**, cobertura total
  **94.30%**; `python3 scripts/check_readme.py` → `README OK`.
- Cenários provados pelo contrato, sem download real: `bm25` forçado
  sem nenhuma chamada ao modelo, inclusive na primeira pergunta do
  `/query`; `auto` sem cache respondendo BM25 com
  `local_files_only=True` em toda chamada e motivo nomeando cache e
  configuração offline; `auto` com cache e `dense` com download
  preservando `dense_score > 0`; `dense` travado respondendo dentro
  do timeout de 0,2s configurado no teste (limite assertado < 3s
  contra trava simulada de 5s); `dense` sem rede nomeando
  `ConnectionError`; modo inválido caindo para BM25 declarado;
  `dense_enabled=False` vencendo `RAG_RETRIEVAL_MODE=dense`;
  `/health` declarando o modo sem carregar modelo.
- CI do PR #40: vermelho esperado nos commits de contrato (`85aaae6`)
  e implementação sem docs (`66562f3`); verde exigido no commit final
  antes do merge, registrado no fechamento da issue.

## Não concluído

- Download real do modelo em modo `dense` não executado nesta etapa
  (fora de escopo baixar modelo pesado; o caminho é provado com modelo
  falso travado/sem rede/com sucesso). Quem operar com
  `sentence-transformers` instalado pode confirmar com
  `RAG_RETRIEVAL_MODE=dense` e `GET /health` após a primeira pergunta.
- `tiktoken` continua baixando o arquivo de encoding na primeira
  execução (limite já documentado no MANUAL); fora do escopo da #35,
  que trata do modelo de embedding.
- Issues #32–#34, VPS/tokens do piloto e branch protection intocados,
  por decisão registrada.

## Bloqueios

- Nenhum nesta etapa.

## Decisões

- Padrão `auto` sem download, em vez de padrão BM25 puro ou download
  com timeout como padrão: clone limpo nunca trava nem baixa sem
  decisão de quem opera, e quem já tem o modelo em cache mantém o
  denso sem configurar nada — os dois critérios da issue ao mesmo
  tempo.
- Timeout por thread daemon com descarte do resultado tardio: a
  primeira pergunta responde dentro do limite declarado mesmo se o
  download continuar em segundo plano; o preço é que o modelo baixado
  tardiamente só entra no próximo reinício, declarado no MANUAL pelo
  motivo em `/health`.
- Modo inválido cai para BM25 declarado em vez de erro fatal: primeira
  execução previsível vale mais que falhar por erro de digitação, e o
  motivo nomeia o valor inválido e os válidos.
- `dense_enabled=False` vence o ambiente: a avaliação mede BM25
  declarado e nenhum `.env` de quem roda pode mudar o número medido.
- `/health` declara modo configurado e estado efetivo separados:
  misturar os dois foi o defeito que a suíte completa pegou nesta
  etapa; separados, o operador vê intenção e realidade sem ambiguidade.

## Próximo passo proposto

- Merge do PR #40 preservando os commits, branch apagada e issue #35
  encerrada no fechamento, conforme autorização de Isma de
  2026-12-31, após CI verde no commit final.
- Fila restante das melhorias, uma por vez e só com decisão de Isma:
  #32 (retrieval com meta numérica), #33 (corpus maior) e #34 (rodada
  real em produção observada).
