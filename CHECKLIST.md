# Checklist de Execução (Estado Atual)

> Atualizado em 2026-12-27, pós-issue #24. Rodada de referência registrada:
> suíte **170 passed, 1 skipped** (issue #12, branch aguardando merge); retrieval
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
- [x] Etapa 9R — Reranker medido com/sem (recall@4 0,65 contra 0,60 no
  teste, latência ~16x) e removido com a dependência órfã, por falta de
  fonte de rótulos fora do golden set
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

1. **Faithfulness/RAGAS real** — depende de modelo LLM com créditos;
   nenhum número foi simulado.
2. **Corpus maior** — Estatuto + documentos sintéticos de teste limitam
   qualidade e generalização das métricas.
3. **Rodada real de métricas em produção** — `/metrics` agrega valores
   reais da rodada; falta operação real.
4. **Gateway LLM** — implementado na issue #12 (allowlist por classe,
   falha fechada, medição real inicial); merge e ZDR/limites da conta
   aguardam Isma.
5. **Qualidade de retrieval** — recall@4 0,575 é baixo; melhoria posterior
   com meta numérica, fora da estabilização.

Detalhe dos inputs humanos em [`PENDING_INPUTS.md`](PENDING_INPUTS.md).
