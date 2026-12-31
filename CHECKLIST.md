# Checklist de Execução (Estado Atual)

> Atualizado em 2026-12-31, pós-issue #43. Rodada de referência registrada:
> suíte **263 passed, 1 skipped** em ~13s sem cobertura (~33s com),
> cobertura 96% de `app/` (gateway em
> 100%); retrieval
> por chunk recall@4 0,575 e precision@4 0,14375 (Etapa 6R, ambiente
> declarado BM25 + gerador determinístico).

## Plano de correção — progresso

Ordem executada: 3 → 7R → 4R → 5R → 6R → 8R → 9R → 10R → 1R.
Relatório de cada etapa em `docs/validation/`, com evidência reproduzível.

- [x] Etapa 2 — Identidade e autorização reais, padrão negar
- [x] Etapa 3 — Fatia vertical real em `/query` (citação ou recusa, ACL E2E)
- [x] Etapa 7R — Segurança no caminho real (injection indireta ponta a ponta)
- [x] Etapa 4R — Retrieval: reinício com busca, corpus múltiplo, denso opcional declarado
- [x] Etapa 5R — Ingestão governável sem contexto inventado
- [x] Etapa 6R — Golden set real de 55 itens, métricas por chunk
  (recall@4=0,575, precision@4=0,14375), ACL gs51–gs55 sem vazamento,
  recusas fora de escopo 5/5 e ambíguos 1/5, ambiente de medição fixado e
  declarado; errata do recall histórico de página registrada
- [x] Etapa 8R — Orçamento no servidor (header ignorado, 429 antes da
  geração), preço genérico removido, classe de sensibilidade por chunk com
  rota/provedor no log e `cost_by_data_class` em `/metrics`
- [x] Etapa 9R — Reranker removido após medição com/sem (recall@4 0,65
  contra 0,60 no teste, latência ~16x), com a dependência órfã, por
  falta de fonte de rótulos fora do golden set
- [x] Etapa 10R — Instalação limpa: `.env.example`/Compose completos,
  código morto removido, README executável, clone limpo respondendo
  `/query` autenticado, CI verde
- [x] Etapa 1R — Verdade documental completa (issue #20)
- [x] Issue #22 — Painel de auditoria por resposta: `GET /audit/{request_id}`
  com chunks/papel/classe/rota/tokens/custo/decisão reais, fronteira de
  papel testada, registro em memória (mergeada na master em `2066a2b`)
- [x] Issue #23 — Frontend viewer/admin: `GET /` com a mesma pergunta nos
  dois papéis lado a lado sobre a API real, sem token embutido, citações
  e auditoria por painel (mergeada na master em `2da8cd4`)
- [x] Issue #24 — Laboratório de injection: 6 cenários medidos no
  `/query` real com corpus malicioso isolado, ACL re-checada no
  `/query` e neutralização registrada na auditoria (mergeada na
  master em `2c5450c`)
- [x] Issue #12 — Gateway LLM com allowlist por classe de dado e falha
  fechada; só classe pública sai do ambiente
- [x] Issue #6 — Faithfulness com LLM real nos 40 itens avaliáveis:
  23/26 = 0,885 entre julgadas, script reproduzível
- [x] Issue #36 — Limpeza documental: 5 `.md` falsos arquivados em
  `docs/archive/`, `CASES.md`/`GLOSSARY.md` corrigidos, plano de
  correção em fonte única, `reports/evals.json` placeholder apagado e
  `check_readme.py` cobrindo os `.md` da raiz
- [x] Issue #38 — Compose seguro por padrão: bind `127.0.0.1:8000:8000`,
  exposição pública só por override explícito de exemplo (não
  ativado), chaves de provedor removido fora do Compose, contrato em
  `tests/test_compose_seguro.py`
- [x] Issue #35 — Primeira execução sem travar no download do modelo:
  `RAG_RETRIEVAL_MODE=bm25|auto|dense`, padrão `auto` sem download
  (só cache local), `dense` com timeout `RAG_EMBED_TIMEOUT_S` e
  fallback BM25 declarado, `/health` declarando o modo; contrato em
  `tests/test_issue35_primeira_execucao.py`
- [x] Issue #41 — Cobertura do gateway (etapa 5 da autoanálise):
  `app/generation/gateway.py` de 71% para 100% com 42 testes de
  comportamento (cliente real com `requests.post` mock, erro/vazio/
  malformada do provedor, teto, allowlist, falha fechada, auditoria
  sem conteúdo); contrato em `tests/test_issue41_gateway_cobertura.py`,
  gate `--cov=app.generation.gateway --cov-fail-under=90`

## Infra e documentos

- [x] `requirements.txt` enxuto e versionado, com pin de `tokenizers`
  justificado no arquivo e denso opcional comentado
- [x] `docker-compose.yml` + `Dockerfile`, `.dockerignore` impedindo `.env`
  na imagem
- [x] CI GitHub Actions: instalação limpa, suíte, cobertura ≥80% e
  `scripts/check_readme.py`
- [x] `docs/DEFINICAO_DE_PRONTO.md` com evidência por critério
- [x] `AGENTS.md` com protocolo de checkpoints e testes-contrato intocáveis

## Pendências restantes (sem maquiagem)

1. **RAGAS completo** — faithfulness medida (23/26); answer relevancy e
   context precision/recall com juiz ainda não rodados.
2. **Corpus maior** — Estatuto + documentos sintéticos de teste limitam
   qualidade e generalização das métricas.
3. **Rodada real de métricas em produção** — `/metrics` agrega valores
   reais da rodada; falta operação real.
4. **Qualidade de retrieval** — ver item 5; gateway e ZDR já resolvidos
   (issues #12 e #6).
5. **Qualidade de retrieval** — recall@4 0,575 é baixo; melhoria posterior
   com meta numérica, fora da estabilização.

Detalhe dos inputs humanos em [`PENDING_INPUTS.md`](PENDING_INPUTS.md).
