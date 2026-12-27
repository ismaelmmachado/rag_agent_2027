# Definição de pronto — rag_agent_2027

Data: 2026-12-26. Este documento é a lista curta e verificável do que
"concluído" significa para este projeto. Item só é marcado como feito com
evidência reproduzível linkada (teste, relatório de etapa ou run de CI).
Até todos os itens fecharem, a descrição correta do projeto é:
**protótipo educacional de arquitetura RAG governável, validação de
qualidade em andamento** — não pronto para cliente nem para LGPD.

## Critérios

- [x] **Identidade nega token inválido.** Token ausente ou inválido não
  vira admin nem viewer; papel vem só de token válido.
  Evidência: Etapa 2 e testes de identidade na suíte
  (`tests/test_identity.py`), verdes na consolidação.
- [x] **Viewer sem chunk admin em nenhum caminho.** ACL por papel
  (`allowed_roles` por chunk) aplicada na busca, no cache e na geração;
  viewer não recebe trecho restrito nem por citação.
  Evidência: testes E2E da Etapa 3 (`tests/test_etapa3_e2e.py`) e
  avaliação de ACL do golden set (gs51–gs55, vazamentos: 0) na 6R.
- [x] **`/query` responde com citação ou recusa.** Sem stub: pipeline
  real de busca, ACL, geração com citação rastreável ou recusa explícita
  quando não há trecho autorizado suficiente.
  Evidência: Etapa 3 aprovada com ressalvas; suíte E2E verde.
- [ ] **Golden set com métricas por chunk e ACL avaliada.** Métrica por
  chunk (não por página), comando único reproduzível, ACL e recusas
  avaliadas pela resposta real. Estado em 2026-12-26: linha de base
  honesta medida — recall@4 por chunk 0,575, precision@4 0,14375
  (40 itens) — mas a Etapa 6R segue em correção (issue #9): recusas
  ainda não avaliadas pela resposta real e PR/CI da branch pendentes.
  Fecha quando a 6R for aprovada e mergeada. RAGAS/faithfulness real
  depende de modelo LLM com créditos (input humano, fora desta lista).
- [x] **Injection indireta testada ponta a ponta.** Chunk malicioso
  indexado de verdade não comanda a resposta: papéis system/user
  separados, delimitadores escapados, teste E2E que falharia sem a
  defesa. Evidência: Etapa 7R saneada na consolidação
  (`tests/test_etapa7.py`).
- [ ] **`/metrics` e orçamento reais no servidor.** Custo calculado dos
  tokens reais no servidor, sem confiar em header do cliente
  (`X-Session-Cost`), teto de orçamento aplicado e `/metrics` com
  valores reais. Estado: não feito — custo ainda é zero fixo e o
  orçamento confia no cliente. É a Etapa 8R, próxima da fila após a 6R
  e a política de roteamento do gateway.
- [ ] **Clone limpo verde no CI.** Qualquer pessoa clona, instala
  `requirements.txt` e a suíte passa no GitHub Actions. Estado: causa
  do erro de coleta identificada e corrigida em 2026-12-26
  (`python -m pytest` no workflow; o binário direto não colocava a raiz
  no `sys.path`). Fecha quando o CI do PR de consolidação rodar a suíte
  completa e o merge para a `master` acontecer com CI verde, exceto
  testes-contrato de etapa em aberto declarados na issue.
- [ ] **Documentação só afirma o que o código faz.** README, CHECKLIST
  e PENDING_INPUTS reconciliados com o estado real, sem métrica de
  página vendida como chunk nem componente declarado sem estar no
  caminho real. Estado: parcial — erratas aplicadas em parte; a
  reconciliação completa é a Etapa 1R, última da fila.

## Fora desta lista (inputs humanos, não bloqueiam a fila)

- Modelo LLM com créditos para faithfulness/RAGAS real.
- Corpus maior que o Estatuto + documentos de teste.
- Rodada real de métricas em produção.
