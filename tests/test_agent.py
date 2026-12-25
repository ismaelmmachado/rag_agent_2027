# Ref: AGENT_SPEC.md / Fase 4
import pytest
from app.agent.planner import validate_plan, check_depends_on
from app.agent.executor import Executor
from app.agent.tools import request_human_approval

def test_unknown_tool_rejected():
    plan = {"thought": "x", "steps": [{"step_id": 1, "tool": "unknown_tool", "arguments": {}, "depends_on": []}]}
    with pytest.raises(ValueError, match="Tool desconhecida"):
        validate_plan(plan)

def test_request_human_approval_pending():
    result = request_human_approval()
    assert result["status"] == "PENDING_HITL"

def test_depends_on_invalid_rejected():
    steps = [{"step_id": 1, "tool": "search_documents", "depends_on": [99]}]
    assert check_depends_on(steps) == False
