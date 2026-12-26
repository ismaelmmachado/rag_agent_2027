# Ref: EVALUATION_FINOPS.md / Cobertura >80% no core
import pytest
from app.agent.planner import check_depends_on, validate_plan
from app.agent.executor import Executor

def test_enricher_stub_removido():
    """O stub enrich_chunk foi removido (Etapa 5R): nenhum caminho invoca
    enrich_chunk; os contextos reais vêm do loader."""
    import importlib.util
    spec = importlib.util.find_spec("app.ingestion.enricher")
    assert spec is None, "enrich_chunk ainda existe"

def test_check_depends_on_cycle_rejected():
    steps = [
        {"step_id": 1, "tool": "a", "depends_on": [2]},
        {"step_id": 2, "tool": "b", "depends_on": [1]},
    ]
    assert check_depends_on(steps) == False

def test_check_depends_on_valid():
    steps = [
        {"step_id": 1, "tool": "a", "depends_on": []},
        {"step_id": 2, "tool": "b", "depends_on": [1]},
    ]
    assert check_depends_on(steps) == True

def test_execute_plan_completed():
    executor = Executor()
    plan = {"thought": "t", "steps": [{"step_id": 1, "tool": "search_documents", "arguments": {}, "depends_on": []}]}
    result = executor.run(plan)
    assert result["status"] == "COMPLETED"

def test_execute_plan_pending_hitl():
    executor = Executor()
    plan = {"thought": "t", "steps": [{"step_id": 1, "tool": "request_human_approval", "arguments": {}, "depends_on": []}]}
    result = executor.run(plan)
    assert result["status"] == "PENDING_HITL"
