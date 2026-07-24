from typing import List


class Model:
    def __init__(self):
        self.mean_episode_error = 0.0

    def predict(self, features: List[float]) -> float:
        raise NotImplementedError


    def save(self, path: str):
        raise NotImplementedError


    def load(self, path: str):
        raise NotImplementedError


    def set_parameters(self, parameters):
        raise NotImplementedError


    def train(self, X, y):
        raise NotImplementedError


    @property
    def parameters(self):
        raise NotImplementedError
