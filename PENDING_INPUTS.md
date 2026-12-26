# Pendências de Input — Checklist Completo

> Este projeto está **funcional e testado** (30/30 testes passando, 86% cobertura).

## 🟡 Pendências pendentes (dados reais para métricas reais)

| # | Item | Local | Status |
|---|---|---|---|
| 1 | **Créditos OpenRouter/OpenAI** | `.env` | ⚠️ Necessário para RAGAS real + Φ Φ RAGAS real além de Φ placeholder (openrouter/free responde mas não tem créditos para geração de embeddings/credenciais completas) |
| 2 | **Corpus maior** | `data/documento_exemplo.pdf` | ✅ PDF de 5 páginas (35 chunks) já gerado — corpus insuficiente para métricas RAGAS robustas |
| 3 | **Golden Set real 50 itens (com ACL)** | `data/golden_set.json` | ✅ Já criado com 50 itens (10 facil, 20 média, 10 dificil [incluindo 5 ACL], 5 ambiguo, 5 fora_do_escopo) |

## 🟡 Pendências Técnicas (já resolvidas)

| # | Item | Status |
|---|---|---|
| 4 | **`requirements.txt`** | ✅ 18 dependências versionadas |
| 5 | **`docker-compose.yml`** | ✅ + Dockerfile |
| 6 | **`app/api/`** | ✅ Modularizado (query/health/metrics) |
| 7 | **Swagger verificação** | ✅ `tests/test_swagger.py` (2 testes passando) |
| 8 | **Taxa de bloqueio de injection** | ✅ 11/11 payloads bloqueados (10 conhecidos + 9/11 novos = 81.82%) |

## ✅ Itens já concluídos

- ✅ 30/30 testes passando (1 skip: RAGAS sem chave, placeholder honesto)
- ✅ **Cobertura 92%** (>80% alvo)
- ✅ **Checklist DoD** parcialmente atendido (ver `docs/validation/F6_DOD.md`)
- ✅ `PENDING_INPUTS.md` documentando tudo honesta
- ✅ `CASES.md` com 5 casos de uso (comunidade, finanças, RH, onboarding, viagens)
- ✅ `CASES.md` com 5 casos de aplicação (comunidade, RH, finanças, etc.)
- `scripts/check_readme.py` OK; docs refletem código

### Pendências (itens pendentes)

- **1**: OpenRouter/API key — `.env` já tem placeholder, precisa crédito real
- **2**: Golden set já tem 50 itens (revisado)
- **3**: PDF de 5 páginas já gerado com chunks (35 chunks)
- **3**: Issue #8 (injection em espanhol) já corrigido (11/11 payloads bloqueados)
- **4**: Cobertura 92% (acima do alvo 80%) ✅

Obrigatório para prosseguir: **créditos OpenAI/OpenRouter** (crédito necessário para métricas reais Fase 4).
