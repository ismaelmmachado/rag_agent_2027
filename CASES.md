# Casos de Aplicação Prática

> Cenários hipotéticos de uso do protótipo `rag_agent_2027`. Descrevem o
> pipeline que o código realmente executa hoje; não são implantações reais
> nem promessa de qualidade de busca (recall@4 medido: 0,575 — ver
> `README.md`).

Pipeline real do `POST /query`: identidade por token (padrão negar) →
sanitização → orçamento acumulado no servidor → cache por pergunta e
papéis → retrieval BM25 com ACL antes do top-k → geração com citação
rastreável ou recusa explícita → log de auditoria e métricas da rodada.
Aprovação humana de ações (HITL) existe só no planner/executor isolado,
fora do caminho do `/query`; nenhum caso abaixo conta com ela.

---

## Caso 1: Consulta a documento normativo

**Entrada:** `POST /query {"question": "Qual o papel do conselho?", "user_token": "..."}`

**Comportamento:** o retrieval só enxerga chunks cujo `allowed_roles`
inclui o papel do token; a resposta cita os trechos usados ou recusa
explicitamente quando o contexto não sustenta resposta. É o caso medido
no golden set sobre o Estatuto da IPI do Brasil.

---

## Caso 2: Documentos internos com papéis distintos

**Cenário:** atas e relatórios marcados `allowed_roles: ["admin"]` ao lado
de documentos públicos `allowed_roles: ["viewer", "admin"]`.

**Comportamento:** token `viewer` nunca recebe chunk admin — a ACL filtra
antes do top-k, e o golden set mede 0 vazamentos nos itens gs51–gs55.
Documento sem papéis declarados na ingestão vai para quarentena, não
para a busca.

---

## Caso 3: Classe de sensibilidade e rota de geração

**Cenário:** documento classificado `sensivel` ao lado de documento
`publica`.

**Comportamento:** classe de sensibilidade é distinta da permissão de
leitura. Só conteúdo `publica` pode ir ao gateway LLM externo (allowlist
por classe, falha fechada); `interna` e `sensivel` ficam no fallback
determinístico local. A rota e o provedor de cada resposta ficam na
auditoria (`GET /audit/{request_id}`).

---

## Caso 4: Pergunta fora do corpus

**Entrada:** pergunta sem relação com os documentos indexados.

**Comportamento:** recusa explícita em vez de resposta inventada. No
golden set, fora de escopo recusa 5/5; perguntas ambíguas recusam só
1/5 com o gerador determinístico — limite declarado, não resolvido.

---

## Caso 5: Auditoria de uma resposta

**Entrada:** `GET /audit/{request_id}` com token no header
`X-User-Token`.

**Comportamento:** devolve chunks usados, papel, classe, rota/provedor,
tokens, custo e decisão da requisição, sem conteúdo bruto e com
fronteira de papel (viewer não lê auditoria de admin). O registro é em
memória: reiniciar o serviço apaga a trilha.

---

## Ver também

- `README.md` — estado real, números medidos e limites honestos
- `MANUAL.md` — instalar, configurar, perguntar, auditar e medir
- `PENDING_INPUTS.md` — inputs humanos pendentes
- `docs/archive/` — documentos históricos arquivados, fora do estado atual
