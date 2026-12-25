# Ref: EVALUATION_FINOPS.md / Seção 4
class SemanticCache:
    def __init__(self):
        self.store = {}

    def get(self, query: str, threshold: float = 0.95) -> dict | None:
        if query in self.store:
            return self.store[query]
        return None

    def set(self, query: str, response: dict):
        self.store[query] = response
