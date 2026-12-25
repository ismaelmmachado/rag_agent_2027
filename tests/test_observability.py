# Ref: OBSERVABILITY.md / RF-10
import json
from app.observability.logger import log_request

def test_log_request_emits_required_fields(capsys):
    log_request(
        request_id="abc-123",
        user_id="u1",
        query="qual orcamento",
        plan={"steps": []},
        retrieval_stats={"hybrid_used": True, "docs_retrieved": 10, "docs_after_acl": 4, "cache_hit": False},
        generation_stats={"model": "gpt-4o-mini", "prompt_tokens": 100, "completion_tokens": 50, "latency_ms": 100, "cost_usd": 0.0001},
        errors=[]
    )
    captured = capsys.readouterr()
    log_line = json.loads(captured.out.strip().splitlines()[-1])
    assert "request_id" in log_line
    assert "plan" in log_line
    assert "retrieval_stats" in log_line
    assert "generation_stats" in log_line
