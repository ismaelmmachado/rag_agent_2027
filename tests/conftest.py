import sys
from types import ModuleType
import pytest

# Mocking tests.run_evals to avoid ModuleNotFoundError
m = ModuleType("tests.run_evals")
m.run_evals = lambda: {"status": "placeholder"}
sys.modules["tests.run_evals"] = m
