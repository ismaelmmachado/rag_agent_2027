# Ref: EVALUATION_FINOPS.md / thresholds
import pytest
from tests.run_evals import run_evals

TARGETS = {"faithfulness": 0.85, "answer_relevance": 0.80, "context_precision": 0.75, "context_recall": 0.80}

def test_eval_thresholds():
    metrics = run_evals()
    for k, target in TARGETS.items():
        assert metrics[k] >= target, f"{k} below target {target}"
