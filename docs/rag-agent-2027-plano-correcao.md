# Plano de correção — rag_agent_2027

Documento para o agente que desenvolve o projeto. Base: análise crítica do código
real em 2026-12-25 (repositório https://github.com/ismaelmmachado/rag_agent_2027).

## Diagnóstico resumido (não reabrir sem evidência)

- `POST /query` devolve sempre `"resposta stub"` com estatísticas inventadas; não
  chama planner, executor, retrieval, cache, reranker, FinOps nem LLM.
- `resolve_identity` ignora o token: qualquer token, inclusive vazio, vira `admin`.
- Golden set tem 50 itens, todos placeholders ("Pergunta fácil 1" / "resposta fácil 1").
- Scripts de avaliação não importam RAGAS nem calculam métrica alguma.
- Busca densa (Chroma) é consultada e descartada; só BM25 decide. Pesos 0.6/0.4 e
  fusão prometidos não são usados.
- Cache é exato por string (não semântico), sem TTL e não é usado pela API.
- Sensibilidade do chunk é heurística por palavra-chave ("conselho"); todo chunk
  nasce `is_verified=True` e freshness 1.0.
- Documentos divergem do código e entre si (cobertura 85/86/92%, contagens de
  testes e de chunks, FINAL_REPORT.md obsoleto). 27 arquivos `.pyc` versionados.

## Regras de execução (valem para todas as etapas)

1. Uma etapa por vez, na ordem. Não pular etapa nem declarar etapa concluída sem
   evidência: comando rodado + saída registrada em `docs/validation/`.
2. Nenhuma métrica pode vir de stub, placeholder ou valor fixo. Se faltar chave,
   dado ou dependência, o comando falha com erro claro — nunca inventa número.
3. Teste que não pode falhar não conta: todo teste novo precisa de assert sobre
   comportamento, e deve falhar no código anterior à correção.
4. Documentação descreve só o que o código faz. Alegação sem evidência sai do texto.
5. Ao fim de cada etapa: relatório curto com o que mudou, arquivos tocados, testes
   rodados com saída real e o que continua pendente. Aguardar aprovação do Isma
   antes da etapa seguinte.

---

## Etapa 1 — Verdade documental e limpeza

Objetivo: nenhum documento afirma o que o código não faz.

Passos:
1. Remover do versionamento os `.pyc` e `__pycache__`; confirmar `.gitignore`.
2. Reescrever README: estado real (protótipo educacional, caminho principal ainda
   não ligado), removendo pipeline e métricas não demonstrados.
3. Atualizar ou arquivar `FINAL_REPORT.md`, relatórios de fase e
   `PENDING_INPUTS.md` para um único estado coerente, com data.
4. Unificar contagens (testes, cobertura, chunks) a partir de uma única rodada
   registrada; se cobertura não for medida, escrever "não medida".

Critério de aceite: busca por "faithfulness", "recall", "validado" e "concluído"
nos documentos só encontra afirmações com evidência linkada ou ressalva explícita.

Prompt para o agente:
"Execute a Etapa 1 do plano de correção do rag_agent_2027: limpeza de .pyc,
verdade documental no README e relatórios, contagens unificadas a partir de uma
rodada real registrada em docs/validation/. Não altere código de aplicação nesta
etapa. Entregue relatório com arquivos tocados e evidências."

## Etapa 2 — Identidade e autorização reais

Objetivo: token inválido nunca vira admin; padrão é negar.

Passos:
1. `resolve_identity` valida o token contra fonte confiável (variável de ambiente
   ou arquivo de configuração fora do Git) e retorna papéis reais; token ausente
   ou inválido resulta em 401.
2. `retrieve(..., user_role=None)` passa a negar (retornar vazio ou erro), nunca
   retornar sem filtro.
3. Testes: token vazio, token lixo, viewer tentando chunk admin pela API, pelo
   cache e pelo retrieval — todos negados; admin acessa o que deve.

Critério de aceite: os testes acima passam e falhariam no código anterior.

Prompt para o agente:
"Execute a Etapa 2: identidade real com padrão negar, papéis de fonte confiável
fora do Git, 401 para token inválido e testes de negação para viewer em API, cache
e retrieval. Registre a saída dos testes em docs/validation/."

## Etapa 3 — Fatia vertical real em /query

Objetivo: pergunta entra, resposta fundamentada sai — ou recusa fundamentada.

Passos:
1. `/query` chama, nesta ordem: identidade → sanitização → cache (com papéis na
   chave) → retrieval autorizado → montagem de contexto → LLM configurado →
   resposta com citações (documento, página, chunk) → observabilidade e FinOps.
2. Sem contexto suficiente, responder recusa explícita ("não encontrei nos
   documentos"), nunca inventar.
3. Remover `"resposta stub"` e estatísticas fixas do caminho normal; estatísticas
   passam a refletir a rodada real.
4. Teste de ponta a ponta: pergunta sobre o PDF de demonstração retorna resposta
   rastreável aos chunks citados; pergunta fora do corpus retorna recusa.

Critério de aceite: teste ponta a ponta verde; nenhum stub no caminho normal.

Prompt para o agente:
"Execute a Etapa 3: ligue /query de ponta a ponta (identidade, sanitização, cache
com papéis, retrieval autorizado, contexto, LLM, citações, recusa fora de escopo,
observabilidade e FinOps reais). Remova a resposta stub. Teste ponta a ponta
obrigatório, com saída registrada."

## Etapa 4 — Retrieval correto

Objetivo: busca híbrida de verdade, ACL sem fome de top-k, reindexação idempotente.

Passos:
1. Fusão denso + BM25 (RRF ou pesos declarados e usados de fato).
2. ACL na consulta ou expansão de candidatos: se os primeiros k forem admin, o
   documento viewer seguinte ainda é retornado ao viewer.
3. IDs estáveis de documento/chunk, com fonte, página e hash; reindexar duas
   vezes não duplica nem mistura papéis; estado reconstruído após reinício.
4. Testes: cenário de top-k faminto por ACL, dupla reindexação, reinício.

Critério de aceite: os três testes passam com evidência registrada.

Prompt para o agente:
"Execute a Etapa 4: fusão denso+BM25 real, ACL sem fome de top-k, IDs estáveis
com proveniência, reindexação idempotente e reconstrução após reinício, com os
testes nomeados no plano."

## Etapa 5 — Ingestão governável

Objetivo: chunk citável e classificação revisável, sem heurística de palavra-chave.

Passos:
1. Chunking por estrutura do documento, preservando tabelas; célula curta não é
   descartada silenciosamente.
2. `allowed_roles` explícito por documento (metadado de ingestão), sem regra
   "contém conselho". Documento sem papéis definidos é rejeitado ou vai para
   quarentena, nunca nasce público.
3. Contextos reais ou removidos: nada nasce `is_verified=True` automaticamente;
   freshness calculada da data do documento ou campo removido.
4. Teste com tabela e documento sensível: chunks citáveis, classificação correta.

Critério de aceite: teste acima verde; nenhum chunk verificado por padrão.

Prompt para o agente:
"Execute a Etapa 5: chunking por estrutura com tabelas preservadas, allowed_roles
explícito por documento sem heurística de palavra-chave, contextos reais ou
removidos, teste com tabela e documento sensível."

## Etapa 6 — Golden set real e avaliação real

Objetivo: métrica de qualidade medida, reproduzível, com custo declarado.

Passos:
1. Golden set de 50 itens reais: pergunta, resposta esperada, chunks-fonte
   esperados e papel de quem pergunta. Composição: 10 fáceis, 20 médias, 10
   difíceis, 5 ambíguas, 5 fora de escopo; dentro delas, 5 de ACL (resposta em
   chunk admin, pergunta como viewer, resposta correta é recusar). Papéis coerentes
   com o sistema (admin/viewer). Placeholder faz o validador falhar.
2. Primeiro métricas determinísticas de retrieval (recall@k, precision@k) sem
   custo de API. Depois RAGAS real com juiz configurado, se o Isma aprovar o custo.
3. Relatório em `docs/validation/EVALS_<data>.md`: faithfulness, context
   precision/recall, modelo juiz, data, custo da rodada e os 10 piores casos
   nomeados. Abaixo da meta não se ajusta a meta: analisa-se a falha.

Critério de aceite: relatório reproduzível por comando único; placeholder reprova.

Prompt para o agente:
"Execute a Etapa 6: golden set real de 50 itens conforme o plano (incluindo 5 de
ACL), validador que reprova placeholder, métricas determinísticas de retrieval e,
com aprovação de custo do Isma, RAGAS real com relatório completo e piores casos."

## Etapa 7 — Segurança em profundidade

Objetivo: documento recuperado é dado não confiável, não instrução.

Passos:
1. Separação estrutural entre instrução do sistema, contexto recuperado e pergunta.
2. Teste de injection indireta: documento malicioso ingerido e recuperado não
   altera o comportamento nem vaza o prompt.
3. Corpus de falsos positivos: perguntas legítimas com "ignore"/"instructions" não
   são bloqueadas indiscriminadamente; blacklist vira camada auxiliar, não única.
4. Logs sem exposição indevida: política de mascaramento/retenção da pergunta.

Critério de aceite: testes de injection indireta e falsos positivos verdes.

Prompt para o agente:
"Execute a Etapa 7: separação instrução/contexto/pergunta, teste de injection
indireta com documento malicioso, corpus de falsos positivos e mascaramento de
logs, conforme o plano."

## Etapa 8 — Observabilidade e FinOps reais

Objetivo: /metrics e orçamento refletem uso real e bloqueiam de fato.

Passos:
1. Métricas agregadas de requisições reais: total, latência, cache hit/miss,
   custo acumulado por sessão.
2. Preços reais por modelo; modelo desconhecido falha alto, não custa zero.
3. Circuit breaker antes da chamada ao LLM: estourar o orçamento bloqueia com
   erro definido e testado.
4. `scripts/monitor.py` lê métricas reais e alerta de verdade.

Critério de aceite: após N consultas, /metrics reflete N; teste de estouro de
orçamento bloqueia.

Prompt para o agente:
"Execute a Etapa 8: métricas reais agregadas, preços reais com falha alta para
modelo desconhecido, circuit breaker de orçamento testado e monitor sobre dados
reais."

## Etapa 9 — Decisão do reranker

Objetivo: ou prova ganho, ou sai.

Passos:
1. Medir recall@k e precision@k com e sem reranker em conjunto não usado em treino.
2. Sem ganho consistente: remover reranker do código e das alegações.
3. Com ganho: documentar features, dados de treino e números dos dois cenários.

Critério de aceite: decisão registrada com números; teste do reranker tem assert
sobre relevância, não só "retornou algo".

Prompt para o agente:
"Execute a Etapa 9: meça retrieval com e sem reranker fora do conjunto de treino
e remova o reranker se não houver ganho consistente, registrando a decisão com
números."

## Etapa 10 — Instalação limpa e CI

Objetivo: clone limpo instala, testa e sobe sem surpresa.

Passos:
1. `requirements.txt` completo e enxuto: declarar dependências diretas reais
   (incluindo dotenv/requests se usados), remover o que não é usado.
2. `.dockerignore` impedindo `.env` na imagem; volumes do Compose alinhados aos
   caminhos que o código usa.
3. CI rodando instalação limpa, testes e cobertura, com saída pública no repo.

Critério de aceite: clone limpo + comandos documentados = testes verdes e API de
pé, sem depender de pacote transitivo não declarado.

Prompt para o agente:
"Execute a Etapa 10: dependências completas e enxutas, .dockerignore, volumes
corretos e CI de instalação limpa com testes e cobertura."

---

## Ordem e dependências

1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10. Não inverter: avaliação (6) antes da
fatia vertical (3) e do golden set real mede placeholder; dado real antes de
identidade (2) contamina a validação.

## Definição de pronto do projeto

Só declarar o sistema validado quando, com evidência registrada: identidade nega
token inválido, viewer não acessa chunk admin em nenhum caminho, /query responde
com citação ou recusa, golden set real roda com métricas reais publicadas (boas ou
ruins), injection indireta testada, /metrics reflete uso real e clone limpo passa
no CI. Até lá, a descrição correta é: protótipo educacional de arquitetura RAG
governável, validação de qualidade em andamento.
