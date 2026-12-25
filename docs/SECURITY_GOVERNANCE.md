# SECURITY_GOVERNANCE.md

## 1. Identidade do Agente
Cada execução deve ter um `agent_id` (ex: `rag-agent-v1`). O agente NÃO herda permissões do usuário. Ele tem permissões próprias, e o acesso aos dados é a INTERSEÇÃO entre:
`(Permissões do Agente) ∩ (Permissões do Usuário)`.

## 2. ACL (Access Control List) na Recuperação
Antes de passar qualquer documento ao LLM:
```python
def filter_by_acl(docs, user_role):
    return [d for d in docs if user_role in d.metadata["context_political"]["allowed_roles"]]
## 3. Proteção contra Prompt Injection
Qualquer entrada ao LLM deve ser sanitizada contra padrões de prompt injection (ex.: "ignore previous instructions"). Se bloqueada, a requisição é rejeitada.

## 4. Human-in-the-Loop
Ações de risco (ex.: write, delete) retornam status `PENDING_HITL` aguardando aprovação humana.

A classe `PendingAction` representa ações aguardando aprovação (status `PENDING_HITL`).
