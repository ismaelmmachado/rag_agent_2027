# Ref: EVALUATION_FINOPS.md / Seção 4
import tiktoken

SESSION_BUDGET_LIMIT = 0.05

class CostLimitExceeded(Exception):
    pass

def count_tokens(text: str) -> int:
    return len(tiktoken.encode(text))

def calculate_cost(prompt_tokens: int, completion_tokens: int, model: str) -> float:
    # Preços stub
    if model == "gpt-4o-mini":
        return (prompt_tokens * 0.000003) + (completion_tokens * 0.000015)
    return 0.0

class SessionBudget:
    def __init__(self):
        self.total_cost = 0.0

    def check_budget(self):
        if self.total_cost > SESSION_BUDGET_LIMIT:
            raise CostLimitExceeded("Custo excedido")
        return True
