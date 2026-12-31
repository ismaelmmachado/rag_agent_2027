# Glossário

Termos do domínio como o código os usa hoje. Estado e números medidos
ficam no `README.md`; aqui só o significado.

- **ACL (controle de acesso por papel)** — cada chunk declara
  `allowed_roles`; o retrieval filtra pelos papéis do token antes do
  top-k, então papel sem permissão nem enxerga o chunk. Papéis de token
  hoje: `viewer` e `admin`, vindos só de token válido em `APP_TOKENS`.
- **Padrão negar** — token ausente ou inválido retorna 401; sem
  `APP_TOKENS` configurado, o `/query` nega tudo.
- **Classe de sensibilidade** — classificação do documento
  (`publica|interna|sensivel`), distinta da permissão de leitura: decide
  a rota de geração, não quem pode ler. Sem declaração na ingestão,
  vale a classe mais restritiva.
- **Quarentena** — destino de documento ingerido sem `allowed_roles`
  explícito: fica fora da busca até alguém declarar os papéis. Nada
  nasce verificado.
- **Chunk** — trecho de documento indexado para busca, com papéis,
  classe de sensibilidade e origem rastreáveis para citação.
- **Retrieval** — busca dos chunks que entram no contexto da resposta.
  Hoje BM25, com denso opcional (`sentence-transformers`, dependência
  comentada no `requirements.txt`); sem ela, `dense_available=False`.
- **Golden set** — conjunto de perguntas com resposta esperada para
  medir qualidade: 55 itens (40 avaliáveis, 5 fora de escopo, 5
  ambíguos, 5 de ACL), em `data/golden_set.json`.
- **recall@4** — fração das perguntas avaliáveis cujo chunk esperado
  aparece entre os 4 primeiros resultados. Medido: 0,575 (17 de 40 sem
  hit). É a métrica que expõe a fraqueza atual da busca.
- **Faithfulness** — fração das respostas geradas que um juiz LLM julga
  sustentadas pelos trechos citados. Medido em amostra: 23/26 = 0,885,
  com juiz da mesma família do gerador (viés declarado).
- **Gateway LLM** — rota opcional de geração externa com allowlist por
  classe de dado e falha fechada: só classe `publica` sai do ambiente,
  e só para provedor/modelo permitidos; qualquer dúvida cai no
  fallback local.
- **Fallback determinístico** — gerador local sem LLM: monta a resposta
  a partir dos trechos recuperados, com citações, ou recusa quando o
  contexto não sustenta resposta. É o caminho padrão sem chave.
- **Recusa** — resposta explícita de que o contexto não sustenta uma
  resposta, em vez de texto inventado. Fora de escopo recusa 5/5 no
  golden set; ambíguos, 1/5.
- **Orçamento (FinOps)** — custo acumulado no servidor por usuário, com
  429 antes da geração ao estourar o limite da sessão; header de custo
  vindo do cliente é ignorado.
- **Auditoria** — registro por requisição (chunks, papel, classe,
  rota/provedor, tokens, custo, decisão), consultável em
  `GET /audit/{request_id}`. Em memória, sem persistência: reiniciar
  apaga a trilha.
- **Injection** — tentativa de fazer o sistema obedecer instrução
  embutida na pergunta ou em documento do corpus. Defesas: sanitização,
  prompt estruturado com delimitadores escapados e ACL re-checada no
  `/query`; laboratório em `tests/injection_lab.py` mede contenção.
