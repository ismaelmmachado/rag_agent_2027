> **Documento histórico (issue #36, 2026-12-31).** Fonte única do plano
> de correção: a cópia divergente que vivia em `docs/validation/` foi
> apagada e o conteúdo mais novo (2026-12-26, que declarava substituir
> o anterior) ficou aqui, no caminho referenciado pelos comentários
> `Ref:` do código. As etapas abaixo já foram executadas; estado
> vigente em `CHECKLIST.md` e relatórios em `docs/validation/`.

# Plano de correção atualizado — rag_agent_2027

Documento para o agente que desenvolve o projeto. Base: reanálise do código real
em 2026-12-26, HEAD `f5a7e27`. Substitui a versão anterior.

## Diagnóstico atualizado (não reabrir sem evidência)

- Etapa 2 concluída. Etapa 8 parcial (store e preços reais; orçamento ainda é
  header do cliente, custo registrado é zero fixo). Etapa 10 parcial (CI e
  `.dockerignore` reais; `numpy` não declarado, `.env.example` sem `APP_TOKENS`).
  Etapa 9 apenas declarada: reranker continua no código, sem medição comparativa.
  Etapas 3, 7R, 4R, 5R e 6R não iniciadas. Documentação em três estados
  divergentes (README pré-Etapa 2, CHECKLIST e PENDING_INPUTS com contagens antigas).
- `/query` continua devolvendo `"resposta stub"` com estatísticas inventadas no
  log; geração, cache, retrieval e FinOps real fora da API. O fallback
  determinístico de `generate_answer` já existe e foi corrigido — não há bloqueio
  técnico para a fatia vertical.
- Pendências de input humano registradas à parte (modelo LLM com créditos,
  corpus maior, rodada real de métricas) — fora da ordem do agente; nenhuma delas
  bloqueia as etapas abaixo.

## Regras de execução

1. Uma etapa por vez, na ordem abaixo; evidência = comando + saída registrada em
   `docs/validation/`.
2. Nenhuma métrica de stub ou placeholder; faltando chave/dado, o comando falha
   alto, nunca inventa número.
3. Teste novo tem assert de comportamento e falha no código anterior. Teste
   enfraquecido para passar conta como etapa não concluída.
4. Documentação descreve só o que o código faz, atualizada na mesma etapa que
   muda o código.
5. Relatório curto por etapa e aprovação do Isma antes da seguinte.
6. Componente fora do caminho real não conta como entregue.
7. Etapa fora da ordem só com justificativa registrada e aprovada pelo Isma;
   "bloqueio" que o próprio código já contorna não é bloqueio.
8. **Papéis definidos, sem concorrência:** quem executa as correções é o agente
   desenvolvedor; quem revisa é o Zeus, somente leitura sobre o GitHub. O Zeus
   não altera o repositório. Cada etapa só é dada como concluída após a revisão
   do Zeus sobre o commit publicado e a aprovação do Isma.

## Protocolo de documentação e revisão (obrigatório por etapa)

Ao terminar cada etapa, antes de pedir a próxima, o agente desenvolvedor:

1. **Atualiza o GitHub** com commit próprio da etapa (mensagem nomeando a etapa,
   ex.: `feat: etapa 3 - fatia vertical em /query`). Nada de commit misturando
   duas etapas.
2. **Documenta o que conseguiu concluir** em `docs/validation/ETAPA<N>_RELATORIO.md`,
   com estas seções, sem omitir nenhuma:
   - **Concluído:** o que foi feito, arquivo a arquivo.
   - **Evidência:** comandos rodados e saída real (testes, cobertura, métricas),
     colados no relatório, não resumidos de memória.
   - **Não concluído:** o que da etapa ficou faltando e por quê — incluindo
     critério de aceite não atingido, declarado como não atingido.
   - **Bloqueios:** o que impediu, com o erro concreto; bloqueio de input humano
     nomeado separadamente dos técnicos.
   - **Decisões:** escolhas de desenho tomadas e alternativas descartadas.
   - **Próximo passo proposto:** a etapa seguinte na ordem do plano, ou
     justificativa para mudar a ordem.
3. **Atualiza os documentos de estado** (README, CHECKLIST, PENDING_INPUTS) na
   mesma etapa, para os três descreverem o mesmo sistema que o código executa.
4. **Para e aguarda:** o Isma leva o commit ao Zeus, que revisa somente leitura
   contra o critério de aceite da etapa e devolve um de três vereditos —
   **aprovada**, **aprovada com ressalvas** (lista o que corrigir na etapa
   seguinte) ou **não aprovada** (lista o que falta, com evidência do código).
   A etapa seguinte só começa após o veredito e a aprovação do Isma.
5. **Divergência de diagnóstico** entre o relatório do agente e a revisão do
   Zeus se resolve com evidência reproduzível (comando + saída), não com
   afirmação. Quem não reproduzir, retira a alegação do documento.

## Ordem de execução

**3 → 7R → 4R → 5R → 6R → 8R → 9R → 10R → 1R.** Sem fatia vertical, todo o
resto mede componente isolado.

---

## Etapa 3 — Fatia vertical real em `/query` (sem depender de LLM)

Objetivo: pergunta entra, resposta fundamentada com citação sai — ou recusa explícita.

Passos:
1. `/query`: identidade → sanitização → cache (papéis na chave) → retrieval
   autorizado sobre corpus indexado na subida da aplicação → `generate_answer`
   (fallback determinístico sem LLM; LLM quando configurado) → resposta com
   citações → log e métricas com números reais da rodada.
2. Remover `"resposta stub"`, estatísticas fixas do log (`docs_retrieved: 1`,
   tokens fixos) e custo/cache fixos.
3. Corpus de demonstração indexado com papéis explícitos, incluindo documento
   admin de teste para provar ACL de ponta a ponta.
4. Testes ponta a ponta via API: pergunta do Estatuto responde com citação
   rastreável; fora de escopo recusa; viewer não recebe conteúdo do documento
   admin nem via cache; token inválido retorna 401.

Critério de aceite: os quatro testes verdes; nenhum stub no caminho normal;
README atualizado na mesma etapa.

Prompt para o agente:
"Execute a Etapa 3: ligue /query de ponta a ponta com generate_answer (fallback
determinístico; LLM opcional), corpus indexado na subida com documento admin de
teste, cache com papéis, log/métricas reais sem estatística fixa, remoção do
stub, testes ponta a ponta via API e README atualizado na mesma etapa. O fallback
dispensa LLM — não registre bloqueio por falta de créditos."

## Etapa 7R — Segurança no caminho real

Objetivo: defesa provada onde o usuário realmente passa.

Passos:
1. Blacklist vira camada auxiliar de verdade: perguntas legítimas com
   "ignore"/"instructions"/"reveal" em contexto normal não são bloqueadas;
   bloqueio só para padrões de comando. Corpus de falsos positivos com assert de
   100% de liberação das legítimas nomeadas.
2. Prompt com papéis separados na API do LLM (system × user) e
   escape/neutralização de delimitadores vindos do chunk (`[/FONTE]`, seções falsas).
3. Teste de injection indireta ponta a ponta: documento malicioso indexado,
   recuperado via `/query`, resposta não obedece nem vaza prompt — com LLM
   mockado em teste, nunca chamada real na suíte.
4. Autenticação antes da sanitização, ou justificativa registrada. Mascaramento
   de log mantido, com política de retenção registrada.

Critério de aceite: testes acima verdes via API; relatório da Etapa 7 corrigido
onde afirmava o que o código não fazia.

Prompt para o agente:
"Execute a Etapa 7R conforme o plano: blacklist auxiliar com falsos positivos a
100%, papéis separados e escape de delimitadores, injection indireta ponta a
ponta via /query com LLM mockado."

## Etapa 4R — Retrieval: reinício, corpus múltiplo e denso

Objetivo: busca sobrevive a reinício e a mais de um documento; denso contribui
ou sai da alegação.

Passos:
1. Reconstruir estado BM25/ACL a partir do Chroma persistido na inicialização;
   teste de reinício **buscando**, não só contando registros.
2. `index_documents` acumula/atualiza por documento sem apagar os demais; teste
   com dois documentos e reindexação de um deles.
3. Embeddings semânticos reais ou, se inviável, declarar BM25 como único sinal e
   remover o peso denso das alegações. Registrar `dense_score` típico antes/depois.
4. Normalização de scores que não zere candidato relevante.

Critério de aceite: testes de reinício-com-busca e corpus múltiplo verdes;
decisão do denso registrada com números.

Prompt para o agente:
"Execute a Etapa 4R: reconstrução após reinício com teste de busca, múltiplos
documentos sem perda, decisão do denso com números."

## Etapa 5R — Fechar o enricher

Objetivo: nenhum caminho de código inventa contexto ou verificação.

Passos:
1. `enrich_chunk` alinhado ao loader (nada nasce verificado, freshness só com
   data, sem domínio inventado) ou removido, com o teste que consagrava o stub
   reescrito para o contrato real.
2. Busca no repo por `is_verified` verdadeiro por padrão e valores fixos de
   contexto: zero ocorrências fora de teste que prove o contrário.

Critério de aceite: busca limpa; teste do enricher prova o contrato governável.

Prompt para o agente:
"Execute a Etapa 5R: corrija ou remova app/ingestion/enricher.py e o teste que
consagrava o stub."

## Etapa 6R — Avaliação honesta e completa

Objetivo: métrica que mede o que o nome diz, sobre todos os itens avaliáveis.

Passos:
1. Validador do golden set em código (schema, ids únicos, placeholder reprova)
   rodando em teste.
2. Métrica por **chunk** (não página), recall@k e precision@k com fórmula
   padrão; errata em todos os documentos renomeando "recall@4=0.95" para acerto
   de página@4 em 40 itens viewer.
3. Documentos admin reais de teste ingeridos com `allowed_roles=["admin"]` para
   os 5 itens de ACL serem avaliáveis; ambíguos e fora de escopo avaliados pela
   resposta do `/query`.
4. Apagar ou reescrever `run_evals.py`/`ragas_evals.py`: sem placeholder, sem
   bug de variável, sem distribuição hardcoded. RAGAS real depende da pendência
   humana de créditos — registrar, não simular.

Critério de aceite: comando único reproduz o relatório; placeholder reprova;
ACL avaliada com documento real.

Prompt para o agente:
"Execute a Etapa 6R: validador em código, métricas por chunk com errata, ACL
avaliável com documento admin de teste, remoção dos scripts placeholder."

## Etapa 8R — Fechar a Etapa 8 de verdade

Objetivo: orçamento e métricas que o cliente não controla.

Passos:
1. Orçamento por sessão **no servidor**: acumulado por identidade/sessão a
   partir de `calculate_cost`, incrementado a cada chamada, bloqueando com 429
   antes da geração. Remover a confiança no header `X-Session-Cost` e corrigir
   o teste que o consagra.
2. Custo e `cache_hit` registrados a partir da rodada real da Etapa 3, sem
   zero/`False` fixos.
3. Monitor lendo métricas de onde elas existem em operação (endpoint `/metrics`
   ou arquivo persistido), com teste que simula processo separado.
4. Testes isolados com `monkeypatch` e store limpa por teste.

Critério de aceite: cliente sem header é bloqueado ao estourar; `/metrics`
reflete N consultas com custo/cache reais; monitor alerta a partir de fonte
operacional.

Prompt para o agente:
"Execute a Etapa 8R: orçamento de sessão no servidor sem header do cliente,
custo/cache reais da rodada, monitor sobre fonte operacional e testes isolados."

## Etapa 9R — Reranker: medir ou remover

Objetivo: decisão com os dois números, ou código fora.

Passos:
1. Medir recall@k/precision@k **por chunk**, com e sem `RerankerMLP` (o teste
   precisa instanciar o reranker; treino/teste separados), sobre o golden set.
2. Sem ganho consistente: remover `app/retrieval/reranker.py`, `scikit-learn`/
   `numpy` se ficarem órfãos, e as alegações. Com ganho: documentar features,
   dados e números.
3. Teste com `persist_dir` temporário, sem poluir `./chroma_db`.

Critério de aceite: relatório com os dois cenários ou reranker ausente do
código e das dependências.

Prompt para o agente:
"Execute a Etapa 9R: meça com e sem reranker por chunk e remova
código/dependências se não houver ganho consistente."

## Etapa 10R — Fechar instalação limpa

Objetivo: clone limpo seguindo só o README sobe e responde.

Passos:
1. Declarar `numpy` ou removê-lo junto com o reranker; remover `openrouter` e
   `app/llm_config.py` se mortos, ou ligá-los de verdade.
2. `.env.example` com `APP_TOKENS` e `LLM_MODEL`; Compose injetando as variáveis
   que o código lê; README com o passo de configurar token antes do primeiro
   `/query`.
3. CI mantida; registrar no relatório o estado da última execução verde.

Critério de aceite: clone limpo seguindo só o README sobe a API e responde
`/query` autenticado sem 401 surpresa.

Prompt para o agente:
"Execute a Etapa 10R: dependências declaradas e enxutas, .env.example e Compose
completos, README executável de ponta a ponta."

## Etapa 1R — Verdade documental

Objetivo: os três documentos descrevem o mesmo sistema que o código executa.

Passos:
1. README reescrito para o estado real; CHECKLIST e PENDING_INPUTS
   reconciliados, contagens de uma única rodada registrada, etapas marcadas
   conforme a prova, não o commit.
2. `check_readme.py` verificando afirmações ou declarando seu limite no README.

Critério de aceite: busca por "faithfulness/recall/validado/concluído" só
encontra afirmação com evidência linkada ou ressalva.

Prompt para o agente:
"Execute a Etapa 1R: reconcilie README, CHECKLIST e PENDING_INPUTS com o
código, contagens de rodada única."

---

## Definição de pronto

Só declarar o sistema validado com evidência registrada de: identidade negando
token inválido; viewer sem acesso a chunk admin em nenhum caminho; `/query`
respondendo com citação ou recusa; golden set com métricas por chunk e ACL
avaliada; injection indireta testada ponta a ponta; `/metrics` e orçamento reais
no servidor; clone limpo verde no CI. Até lá, a descrição correta é:
**protótipo educacional de arquitetura RAG governável, validação de qualidade em
andamento** — com identidade real, ingestão governável, golden set real, store de
métricas e CI como avanços comprovados; fatia vertical ainda ausente.
