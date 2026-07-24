from lib.policies.model.base import Model
from .base import FutureCostEstimator
from typing import List


class TrainableFutureCostEstimator(FutureCostEstimator):
    def __init__(self, model: Model):
        self.model = model


    def train(self, X: List[List[float]], y: List[float]):
        self.model.train(X, y)
        self.mean_episode_error = self.model.mean_episode_error
