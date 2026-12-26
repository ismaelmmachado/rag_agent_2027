# Etapa 2 — Relatório (Identidade e autorização reais)

Data: 2026-12-26 · Plano: `docs/rag-agent-2027-plano-correcao.md` (Etapa 2)

## O que mudou

1. **`resolve_identity` com padrão NEGAR** (`app/core/security.py`):
   - Nova exceção `InvalidToken`
   - Valida token contra fonte confiável: variável de ambiente `APP_TOKENS` (formato `token:papel,token2:papel2`) — fora do Git
   - Token ausente/vazio/inválido → `InvalidToken`
   - Sem fonte configurada → nega tudo (nunca retorna admin por padrão)
2. **`retrieve(..., user_role=None)` nega** (`app/retrieval/hybrid.py`): sem papel, retorna lista vazia — nunca busca sem filtro
3. **`POST /query` retorna 401** para token inválido/ausente (`app/api/query.py`); loga `["invalid_token"]` na observabilidade
4. **`requirements.txt`**: adicionado `python-dotenv==1.2.4` (dependência real usada, faltava)

## Testes (regra 3 do plano: devem falhar antes da correção — confirmado)

Novos (`tests/test_identity.py`, 5 testes — **todos falharam no código anterior, todos passam agora**):
- token válido retorna papel real (admin/viewer)
- token vazio negado
- token lixo negado
- sem fonte configurada negado
- `retrieve(user_role=None)` retorna vazio

Atualizados (`tests/test_api.py`, agora 6 testes): 200 com token válido; **401** para lixo, vazio e sem fonte; 400 injection; health. `tests/test_retrieval.py::test_hybrid_retriever` atualizado para exigir `user_role`.

## Evidência (rodada real, 2026-12-26)

```
python3 -m pytest tests/ -q
→ 38 passed, 1 skipped

python3 -m pytest tests/ --cov=app --cov-report=term -q
→ TOTAL 292 stmts, 41 miss, 86% cobertura

python3 scripts/check_readme.py
→ README OK
```

## Arquivos tocados

- `app/core/security.py` (resolve_identity reescrito + InvalidToken)
- `app/retrieval/hybrid.py` (retrieve nega sem user_role)
- `app/api/query.py` (401 para token inválido)
- `tests/test_identity.py` (novo, 5 testes)
- `tests/test_api.py` (reescrito: contrato 401)
- `tests/test_retrieval.py` (test_hybrid_retriever exige user_role)
- `requirements.txt` (+python-dotenv)

## Pendências desta etapa — nenhuma

## Próxima etapa: Etapa 3 (fatia vertical real em /query)

**Depende de LLM funcional** (hoje bloqueado: OpenRouter free retorna `content: None`/429). Conforme decisão do Isma: registrar o bloqueio honestamente e avançar para a próxima etapa executável (Etapa 4 — retrieval correto).
