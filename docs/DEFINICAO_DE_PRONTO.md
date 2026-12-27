# Definição de pronto — rag_agent_2027

Data: 2026-12-27 (versão pós-Etapa 10R, fechada na 1R). Este documento é a lista curta e verificável do
que "concluído" significa para este projeto. Item só é marcado como
feito com evidência reproduzível linkada (teste, relatório de etapa ou
run de CI). Até todos os itens fecharem, a descrição correta do
projeto é: **protótipo educacional de arquitetura RAG governável,
validação de qualidade em andamento** — não pronto para cliente nem
para LGPD.

## Critérios

- [x] **Identidade nega token inválido.** Token ausente ou inválido não
  vira admin nem viewer; papel vem só de token válido.
  Evidência: Etapa 2 e testes de identidade na suíte
  (`tests/test_identity.py`).
- [x] **Viewer sem chunk admin em nenhum caminho.** ACL por papel
  (`allowed_roles` por chunk) aplicada na busca, no cache e na geração.
  Evidência: testes E2E da Etapa 3 e avaliação de ACL do golden set
  na 6R (gs51–gs55, vazamentos: 0, admin recuperando 5/5).
- [x] **`/query` responde com citação ou recusa.** Sem stub: pipeline
  real de busca, ACL, geração com citação rastreável ou recusa
  explícita por grounding quando o trecho recuperado não sustenta a
  pergunta. Evidência: Etapa 3; recusas fora de escopo 5/5 medidas na
  6R pela resposta real.
- [x] **Golden set com métricas por chunk e ACL avaliada.** Comando
  único reproduzível (`tests/retrieval_metrics.py`), unidade chunk,
  hit por âncora no top-k. Linha de base honesta (6R, 2026-12-26):
  recall@4 **0,575**, precision@4 **0,14375**, 40 itens, 17 sem hit;
  ACL 0 vazamentos; recusas fora de escopo 5/5, ambíguos 1/5 (limite
  do gerador determinístico sem LLM). Errata registrada: o recall
  histórico de 0,95 era acerto de página. Evidência: relatório
  `docs/validation/ETAPA6R_RELATORIO.md`, PR #11 com CI verde.
  Qualidade de busca segue baixa — medir não é resolver; melhoria de
  retrieval é trabalho posterior com meta numérica. RAGAS/faithfulness
  real depende de modelo LLM (input humano, fora desta lista).
- [x] **Injection indireta testada ponta a ponta.** Chunk malicioso
  indexado de verdade não comanda a resposta. Evidência: Etapa 7R
  saneada (`tests/test_etapa7.py`).
- [x] **`/metrics` e orçamento reais no servidor.** Etapa 8R
  (issue #14, PR #15): orçamento acumulado no servidor por usuário
  com header do cliente ignorado e 429 antes da geração, preço
  genérico `"llm"` removido, classe de sensibilidade por chunk com
  rota/provedor no log de auditoria e `cost_by_data_class` em
  `/metrics`. Evidência: suíte 105 passed, 1 skipped, cobertura
  86,64%, relatório `docs/validation/ETAPA8R_RELATORIO.md`.
  Gateway/LLM real e allowlist com falha fechada seguem fora desta
  lista, como decisão própria (issue #12).
- [x] **Clone limpo verde no CI.** Merge da consolidação + 6R na
  `master` em `85e0aec` (2026-12-27), CI da master verde
  (run 52086048367) e clone limpo reproduzido: instalação do
  `requirements.txt` e suíte completa com 100 passed, 1 skipped,
  cobertura 86,74%. Etapa 10R (issue #18): `.env.example`/Compose
  completos, código morto removido, README executável e clone limpo
  com venv novo respondendo `/query` autenticado; evidência em
  `docs/validation/ETAPA10R_RELATORIO.md`.
- [x] **Componente sem prova não fica.** Reranker MLP medido com/sem
  no golden set fora do treino (Etapa 9R, issue #16): ganho de
  +1 item em 20 no teste com latência ~16x e sem fonte de rótulos
  fora do instrumento de avaliação; removido com a dependência
  órfã. Evidência: `docs/validation/ETAPA9R_RELATORIO.md`.
- [x] **Documentação só afirma o que o código faz.** Etapa 1R
  (issue #20): README, CHECKLIST, PENDING_INPUTS, este documento e
  AGENTS.md reconciliados com o estado pós-10R, números da rodada
  registrada, limites honestos e limite do `check_readme.py`
  declarado. Evidência: `docs/validation/ETAPA1R_RELATORIO.md` e
  contrato `tests/test_etapa1.py`.

## Fora desta lista (inputs humanos, não bloqueiam a fila)

- Modelo LLM com créditos para faithfulness/RAGAS real.
- Corpus maior que o Estatuto + documentos de teste.
- Rodada real de métricas em produção.
