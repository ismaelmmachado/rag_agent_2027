# Ref: EVALUATION_FINOPS.md / Seção 4
import hashlib

class SemanticCache:
    def __init__(self):
        self.store = {}

    def _make_key(self, query: str, user_roles: set) -> str:
        # Chave inclui a query e o conjunto de roles (garante isolamento entre papéis)
        roles_hash = hashlib.md5(",".join(sorted(user_roles)).encode()).hexdigest()
        return f"{roles_hash}|{query}"

    def get(self, query: str, user_roles: set, threshold: float = 0.95) -> dict | None:
        key = self._make_key(query, user_roles)
        return self.store.get(key)

    def set(self, query: str, user_roles: set, response: dict):
        key = self._make_key(query, user_roles)
        self.store[key] = response
