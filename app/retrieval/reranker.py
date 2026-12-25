# Ref: EVALUATION_FINOPS.md / RF-02
import numpy as np
from sklearn.neural_network import MLPRegressor

class RerankerMLP:
    def __init__(self):
        self.model = MLPRegressor(hidden_layer_sizes=(128, 64, 32), max_iter=500, random_state=42)

    def fit(self, features: list[list[float]], scores: list[float]):
        self.model.fit(features, scores)

    def predict(self, features: list[list[float]]) -> list[float]:
        return self.model.predict(features)
