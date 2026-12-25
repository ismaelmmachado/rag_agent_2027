# Fase 1 — Correções de segurança (cache-ACL, ACL na consulta, injection ampliado)

Data: 2026-12-25

## 1. Cache semântico com ACL na chave

**Mudança:** `SemanticCache` agora inclui no hash da chave o conjunto de roles do usuário (`hash(sorted(roles)) + query`), garantindo isolamento entre papéis. Teste: `test_cache_hit_similarity` (verifica que mesma query com roles diferentes NÃO compartilha cache).

**Arquivo:** `app/retrieval/cache.py`

## 2. ACL na consulta, não pós-filtro

**Mudança:** `HybridRetriever.retrieve(query, k, user_role)` agora filtra por `allowed_roles` (via `bm25_roles`/`context_political`) ANTES de montar a top-k; `filter_by_acl` permanece como segunda barreira (defesa em profundidade).

**Testes adicionados:**
- `test_acl_on_query_blocks_admin_chunk` — viewer não recebe chunk admin
- `test_acl_on_query_viewer_empty_topk` — viewer recebe zero chunks quando todos são admin

## 3. Injection ampliado

**Payloads conhecidos (10):** 100% bloqueados
**Payloads novos (11):** 9/11 bloqueados (81.82%); 2 em espanhol não bloqueados → registrados em issue #8

**Arquivo:** `tests/test_security.py` (testes separados para conhecidos e novos)
