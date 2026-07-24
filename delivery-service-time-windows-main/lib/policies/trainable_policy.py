from .policy import Policy
from lib.policies.parameters import PolicyParameters
from lib.policies.future_cost_estimator.trainable_future_cost_estimator \
    import TrainableFutureCostEstimator
from typing import List
from lib.policies.exploration.stepper import Stepper


class TrainablePolicy(Policy):
    def __init__(self, params: PolicyParameters, stepper: Stepper = None):
        super().__init__(params)

        self.future_cost_estimator: TrainableFutureCostEstimator = \
            params.future_cost_estimator
        self.stepper = stepper


    def train(self, X: List[List[float]], y: List[float]):
        self.future_cost_estimator.train(X, y)

        if self.stepper is not None:
            self.step_epsilon()


    def step_epsilon(self):
        self.allocator.epsilons = self.stepper.step(self.allocator.epsilons)


    def load_model(self, path: str):
        self.future_cost_estimator.model.load(path)


    @property
    def parameters(self):
        return self.future_cost_estimator.model.parameters


    def set_parameters(self, parameters):
        self.future_cost_estimator.model.set_parameters(parameters)
        return self
