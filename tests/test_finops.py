# Ref: EVALUATION_FINOPS.md / Seção 4
import pytest
from app.finops.budget import SessionBudget, CostLimitExceeded, SESSION_BUDGET_LIMIT
from app.retrieval.cache import SemanticCache

def test_budget_exceeded():
    budget = SessionBudget()
    budget.total_cost = SESSION_BUDGET_LIMIT + 0.01
    with pytest.raises(CostLimitExceeded):
        budget.check_budget()

def test_cache_hit_similarity():
    cache = SemanticCache()
    roles = {"admin"}
    cache.set("qual orcamento?", roles, {"answer": "x"})
    # Pergunta idêntica com mesmos roles -> hit
    hit = cache.get("qual orcamento?", roles)
    assert hit is not None
    # Pergunta idêntica com roles diferentes -> miss (isolamento por papel)
    miss = cache.get("qual orcamento?", {"viewer"})
    assert miss is None
    # Pergunta diferente -> miss
    miss2 = cache.get("outra pergunta", roles)
    assert miss2 is None
