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
    cache.set("qual orcamento?", {"answer": "x"})
    hit = cache.get("qual orcamento?")
    assert hit is not None
    miss = cache.get("outra pergunta")
    assert miss is None
