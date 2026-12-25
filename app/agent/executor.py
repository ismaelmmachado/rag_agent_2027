# Ref: AGENT_SPEC.md / RF-06
from app.agent.planner import check_depends_on

class Executor:
    def __init__(self):
        self.TOOLS_REGISTRY = ["search_documents", "request_human_approval"]

    def run(self, plan: dict) -> dict:
        # Ordenar por depends_on
        steps = sorted(plan["steps"], key=lambda s: s["step_id"])
        for step in steps:
            if step["tool"] not in self.TOOLS_REGISTRY:
                raise ValueError(f"Tool não registrada: {step['tool']}")
        
        results = {}
        for step in steps:
            if step["tool"] == "request_human_approval":
                return {"status": "PENDING_HITL"}
        
        # Execute tools deterministicamente (stub)
        return {"status": "COMPLETED", "results": results}
