# Ref: EVALUATION_FINOPS.md / Seção 4
import tiktoken

SESSION_BUDGET_LIMIT = 0.05

class CostLimitExceeded(Exception):
    pass

def count_tokens(text: str) -> int:
    encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))

# Tabela de preços reais por modelo (USD por 1K tokens) — Etapa 8 do plano de correção.
# Fonte: páginas públicas de preços dos provedores. Ajuste conforme contrato vigente.
MODEL_PRICES = {
    # OpenAI (https://openai.com/pricing)
    "gpt-4o-mini": {"input": 0.00015 / 1000, "output": 0.00060 / 1000},
    "gpt-4o": {"input": 0.0025 / 1000, "output": 0.01 / 1000},
    # OpenRouter free models custam 0 ao usuário, mas declaramos o preço de tabela 0
    "openrouter/free": {"input": 0.0, "output": 0.0},
    # Groq tier gratuito (issue #12): custo zero dentro da cota oficial;
    # teto diário de tokens no gateway, não preço inventado.
    "openai/gpt-oss-20b": {"input": 0.0, "output": 0.0},
    "openai/gpt-oss-120b": {"input": 0.0, "output": 0.0},
    # Fallback determinístico e recusas locais (Etapa 3/8)
    "deterministico-grounded": {"input": 0.0, "output": 0.0},
    "recusa-sem-relevancia": {"input": 0.0, "output": 0.0},
    "recusa-sem-contexto": {"input": 0.0, "output": 0.0},
    "recusa-fora-de-escopo": {"input": 0.0, "output": 0.0},
}


def calculate_cost(prompt_tokens: int, completion_tokens: int, model: str) -> float:
    """Calcula custo real por tokens e modelo.

    Etapa 8 do plano: modelo desconhecido FALHA ALTO — nunca custa zero
    silenciosamente (um custo inventado a zero esconderia gastos reais).
    """
    if model not in MODEL_PRICES:
        raise ValueError(
            f"Modelo desconhecido: {model!r}. Preços definidos para: {sorted(MODEL_PRICES)}. "
            "Adicione o modelo a MODEL_PRICES com preços reais antes de usá-lo."
        )
    precos = MODEL_PRICES[model]
    return (prompt_tokens * precos["input"]) + (completion_tokens * precos["output"])

class SessionBudget:
    def __init__(self):
        self._user_costs = {}
        self.total_cost = 0.0  # Backward compatibility

    def get_cost(self, user_id: str) -> float:
        # Usuário novo começa em zero: herdar o total global bloquearia
        # quem nunca gastou (exposto pela suíte completa da issue #22).
        # O fallback total_cost fica só para o usuário padrão legado.
        if user_id in self._user_costs:
            return self._user_costs[user_id]
        return self.total_cost if user_id == "default_user" else 0.0

    def add_cost(self, user_id: str, cost: float):
        self._user_costs[user_id] = self.get_cost(user_id) + cost
        self.total_cost = sum(self._user_costs.values())

    def check_budget(self, user_id: str = "default_user"):
        if self.get_cost(user_id) > SESSION_BUDGET_LIMIT:
            raise CostLimitExceeded(f"Custo excedido para usuário {user_id}")
        return True

# Instância global para o servidor
budget_service = SessionBudget()
