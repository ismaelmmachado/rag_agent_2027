---

## Documento 4: `AGENT_SPEC.md` (Plan-and-Execute)

---

# AGENT_SPEC.md

## 1. O Planejador
O planejador NÃO é um loop ReAct. Ele gera um plano completo em uma única chamada LLM.

### Prompt do Planejador (System)
Você é um planejador determinístico. Sua saída DEVE ser um JSON válido seguindo o schema:
{
"thought": "breve raciocínio",
"steps": [
{
"step_id": 1,
"tool": "search_documents",
"arguments": {"query": "...", "k": 4, "hybrid": true},
"depends_on": []
}
]
}
NUNCA invente ferramentas fora da lista: [search_documents, calculate, request_human_approval].

text

## 2. O Executor
O executor é um script Python determinístico.
### Regras:
1.  Validar JSON contra Schema (Pydantic).
2.  Verificar se todas as ferramentas estão no registro `TOOLS_REGISTRY`.
3.  Executar em ordem topológica (`depends_on`).
4.  Se `tool == "request_human_approval"`, pausar e retornar status `PENDING_HITL`.
5.  Se qualquer step falhar 2 vezes, abortar e retornar fallback seguro.

## 3. Memória de Curto Prazo
O estado da conversa (`chat_history`) DEVE ser passado no prompt do planejador, limitado aos últimos 5 turnos (token budget).


Proibido o uso de `create_react_agent` e loops ReAct (ver Regra R6 do documento arquivado em docs/archive/ORCHESTRATION_PI_DEV.md).
