# Ref: AGENT_SPEC.md / RF-05, RF-06
import json
from pydantic import BaseModel, validator

class PlanSchema(BaseModel):
    thought: str
    steps: list[dict]
    tool_registry: list[str] = ["search_documents", "request_human_approval"]

VALID_TOOLS = ["search_documents", "request_human_approval"]

def validate_plan(plan: dict) -> dict:
    """Valida o plano contra o schema pydantic."""
    schema = PlanSchema(**plan)
    # Verifica se as tools são válidas
    for step in schema.steps:
        if step["tool"] not in VALID_TOOLS:
            raise ValueError(f"Tool desconhecida: {step['tool']}")
    return schema

def check_depends_on(steps: list[dict]) -> bool:
    """Verifica se depends_on são válidos (sem ciclos ou referências inexistentes)."""
    step_ids = {s["step_id"] for s in steps}
    for s in steps:
        for dep in s.get("depends_on", []):
            if dep not in step_ids:
                return False
    # Verificar ciclos (via DFS)
    visited = {}
    def visit(node, stack):
        if node in stack: return False
        if node in visited: return visited[node]
        stack.add(node)
        for s in steps:
            if s["step_id"] == node:
                for dep in s.get("depends_on", []):
                    if not visit(dep, stack): return False
        stack.remove(node)
        visited[node] = True
        return True
    for s in steps:
        if not visit(s["step_id"], set()):
            return False
    return True
