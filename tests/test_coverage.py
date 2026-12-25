# Ref: EVALUATION_FINOPS.md / Cobertura >80% no core
import pytest
from app.ingestion.enricher import enrich_chunk
from app.agent.planner import check_depends_on, validate_plan
from app.agent.executor import Executor

def test_enricher_adds_contexts():
    chunk = {"content": "texto", "context_political": {"allowed_roles": ["admin"]}}
    result = enrich_chunk(chunk)
    assert "context_semantic" in result
    assert "context_temporal" in result
    assert "context_operational" in result
    assert "context_political" in result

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
