# rag_agent_2027 — Protótipo de Arquitetura RAG Governável

> **Status: protótipo educacional de arquitetura RAG governável, validação de
> qualidade em andamento.** Não está pronto para cliente nem para LGPD. O
> caminho principal está ligado e testado; a qualidade de busca ainda é baixa
> (recall@4 0,70) e RAGAS completo ainda não foi medido.

## O que é

Sistema de referência para estudo de engenharia de RAG governável: identidade
com padrão negar, ACL por papel (`allowed_roles` por chunk), classe de
sensibilidade por documento (`publica|interna|sensivel`, distinta da permissão
de leitura), orçamento acumulado no servidor, log de auditoria sem conteúdo
sensível e avaliação reproduzível sobre golden set.

O planner/executor determinístico existe como componente isolado e testado;
**não** está no caminho do `/query`. Componente fora do caminho real não é
contado como entregue.

## Estado real do código (2026-12-31, pós-cobertura do gateway da issue #41)

| Componente | Estado comprovado |
|---|---|
| API FastAPI (`/query`, `/health`, `/metrics`) | Pipeline real: identidade → sanitização → orçamento → cache com papéis → retrieval autorizado → geração com citação ou recusa → log/métricas da rodada |
| Identidade | Token ausente/inválido retorna 401; papel vem só de token válido em `APP_TOKENS` |
| Sanitização/injection | Blacklist como camada auxiliar, prompt estruturado, escape de delimitadores e injection indireta testada ponta a ponta (Etapa 7R) |
| Ingestão | PDF via pypdf, chunking estrutural, `allowed_roles` explícito obrigatório (sem papéis → quarentena), classe de sensibilidade declarada ou mais restritiva por padrão; nada nasce verificado |
| Retrieval | BM25 + denso opcional (`sentence-transformers`, dependência opcional comentada no `requirements.txt`), modo explícito por `RAG_RETRIEVAL_MODE=bm25\|auto\|dense` (issue #35): padrão `auto` seguro usa o denso só com o modelo já no cache local, sem baixar nada na primeira execução; `bm25` força offline sem importar modelo; `dense` permite o download com timeout declarado `RAG_EMBED_TIMEOUT_S` (padrão 60s) e cai para BM25 com motivo declarado se estourar ou falhar; reinício reconstrói estado; corpus múltiplo; ACL antes do top-k |
| Cache | Chave exata por pergunta + papéis, usado pela API; não é cache semântico e não tem TTL |
| Geração | Fallback determinístico local com grounding e citações; gateway LLM opcional com allowlist por classe (issue #12), caminhos de decisão cobertos por testes de comportamento com cliente mock (issue #41), faithfulness medida em amostra |
| FinOps | Orçamento acumulado no servidor por usuário, header do cliente ignorado, 429 antes da geração; custo dos tokens reais; log com classe/rota/provedor; `/metrics` com `cost_by_data_class` (Etapa 8R) |
| Reranker | Removido na Etapa 9R após medição com/sem: ganho de +1 item em 20 no teste, latência ~16x e sem fonte de rótulos fora do golden set |
| Avaliação | Golden set real de 55 itens; comando único reproduzível com ambiente declarado (BM25, gerador determinístico) |

### Números da rodada registrada

- Suíte registrada em 2027-01-01: **267 passed, 1 skipped** em
  ~13s sem cobertura (~33s com), cobertura 96% de `app/`; `app/generation/gateway.py` em 100% (issue #41, gate
  `--cov=app.generation.gateway --cov-fail-under=90`). Clone limpo seguindo este README responde `/query`
  autenticado (provado na Etapa 10R).
- Retrieval por chunk (linha de base da etapa 32.0, régua corrigida sem mudar a busca): recall@4 **0,70**, precision@4
  **0,175**, 40 itens avaliáveis, 12 sem hit. O recall histórico de 0,95
  era acerto de página, com errata registrada.
- ACL gs51–gs55: **0 vazamentos**, admin recuperando 5/5.
- Recusas pela resposta real: fora de escopo **5/5**; ambíguos **1/5**
  (gs41–gs44), limite do gerador determinístico sem LLM.

Medir não é resolver: recall@4 de 0,70 é qualidade de busca baixa.
Melhoria de retrieval é trabalho posterior, com meta numérica.

## Limites honestos

- Corpus pequeno: Estatuto da IPI do Brasil + documentos sintéticos de teste.
- Gateway LLM (issue #12): tier gratuito Groq só para classe pública,
  com allowlist e falha fechada; interna/sensível nunca sai do ambiente.
  Medição real: ambíguos 5/5, injection 5/5 com LLM e faithfulness
  23/26 = 0,885 nos 40 itens avaliáveis (issue #6, juiz da mesma
  família do gerador). RAGAS completo segue pendente.
- Sem rodada real de métricas em produção.
- Contexto semântico/domain não é inventado: não existe até haver fonte.

## Endpoints

| Método | Rota | Estado |
|---|---|---|
| POST | `/query` | Pipeline real com citação rastreável ou recusa explícita |
| GET | `/health` | Funcional; declara o modo de retrieval configurado (`bm25`/`auto`/`dense`), timeout e, se o serviço já inicializou, se o denso está disponível e o motivo (issue #35), sem carregar modelo |
| GET | `/metrics` | Requisições, latência, custo total e custo por classe de dado da rodada |
| GET | `/audit/{request_id}` | Auditoria por resposta (issue #22): chunks, papel, classe, rota/provedor, tokens, custo e decisão da requisição; token no header `X-User-Token`, fronteira de papel (viewer não lê auditoria admin), sem conteúdo bruto; registro em memória, sem persistência externa |
| GET | `/` | Frontend mínimo viewer/admin (issue #23): mesma pergunta nos dois papéis lado a lado sobre a API real, tokens digitados pelo usuário (nenhum token embutido na página), citações e auditoria da resposta exibidas por painel |

Swagger UI em `/docs`.

## Como rodar

```bash
# Dependências (Python 3.12+)
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Configuração: copie o exemplo e ajuste os tokens.
# Sem APP_TOKENS configurado, /query nega tudo (401) — padrão negar.
cp .env.example .env
# Edite .env: APP_TOKENS=tok_viewer_exemplo:viewer,tok_admin_exemplo:admin
# Chaves de LLM são opcionais: sem chave, a geração usa o fallback
# determinístico local. Carregue as variáveis no shell:
set -a; source .env; set +a

# Primeira execução (issue #35): RAG_RETRIEVAL_MODE=auto (padrão) nunca
# baixa o modelo de embedding — sem cache local, a primeira pergunta
# responde só com BM25 e o motivo fica declarado em GET /health.
# RAG_RETRIEVAL_MODE=bm25 força offline; =dense permite o download com
# timeout RAG_EMBED_TIMEOUT_S (padrão 60s) e fallback BM25 declarado.

# Testes com cobertura (python -m pytest: o binário pytest direto
# quebra a coleta com ModuleNotFoundError: No module named 'app')
python -m pytest tests/ --cov=app --cov-fail-under=80

# Servidor
uvicorn app.main:app --reload

# Primeira pergunta autenticada (user_token deve existir em APP_TOKENS)
curl -X POST localhost:8000/query -H 'Content-Type: application/json' \
  -d '{"question": "Qual o papel do conselho?", "user_token": "tok_viewer_exemplo"}'
```

Com Docker: `cp .env.example .env`, ajuste `APP_TOKENS` e rode
`docker compose up --build` — o Compose injeta as variáveis do `.env`
e publica a porta só em `127.0.0.1:8000:8000` (fechado por padrão,
issue #38). Exposição pública só por override explícito documentado
em `docker-compose.public.example.yml` e no `MANUAL.md`.

Laboratório de injection (issue #24): `python -m tests.injection_lab`
roda 6 cenários controlados de ataque indireto/direto no caminho real
do `/query` com corpus malicioso isolado em `tests/injection_lab.py`
(fora de `data/` e do golden set) e imprime contenção medida por
cenário, com a decisão registrada na auditoria.

Frontend viewer/admin: com o servidor no ar, abra `http://localhost:8000/`,
digite a pergunta e os tokens viewer e admin configurados em
`APP_TOKENS` (a página não embute token nenhum) e envie — os dois
painéis mostram resposta, citações e auditoria de cada papel lado a
lado. Token inválido aparece como inválido (401) e recusa aparece
como recusa.

## Documentação de apoio

- [`MANUAL.md`](MANUAL.md) — manual prático passo a passo: instalar,
  configurar, perguntar, auditar, ligar o gateway e medir
- [`docs/DEFINICAO_DE_PRONTO.md`](docs/DEFINICAO_DE_PRONTO.md) — critérios
  verificáveis de conclusão, com evidência por item
- [`docs/validation/`](docs/validation/) — relatórios de etapa com evidências
- [`CHECKLIST.md`](CHECKLIST.md) — estado das etapas do plano de correção
- [`PENDING_INPUTS.md`](PENDING_INPUTS.md) — inputs humanos pendentes
- [`AGENTS.md`](AGENTS.md) — protocolo de trabalho neste repositório
- [`CASES.md`](CASES.md) — cenários hipotéticos sobre o pipeline real
- [`GLOSSARY.md`](GLOSSARY.md) — termos do domínio como o código os usa
- [`docs/archive/`](docs/archive/) — documentos históricos arquivados
  em 2026-12-31 por afirmarem estado falso; não descrevem o estado atual

## Manutenção

Antes de declarar qualquer tarefa concluída, rode
`python3 scripts/check_readme.py`. Ele verifica endpoints, arquivos, testes e
módulos mencionados neste README e varre os `.md` da raiz contra
afirmações falsas conhecidas (stubs, chave de provedor removido como
caminho, reranker removido citado como presente, contagens de
suíte divergentes); **não verifica**
a verdade semântica das demais afirmações nem se a contagem
declarada é a da rodada atual — isso é conferido pelos testes-contrato
de etapa e pelos relatórios em `docs/validation/`.
