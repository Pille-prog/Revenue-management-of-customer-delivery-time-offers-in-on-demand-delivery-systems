from .stepper import Stepper
from typing import List


class LinearStepper(Stepper):
    def __init__(self, lower_bounds: List[float], steps: List[float]):
        super().__init__(lower_bounds)
        self.steps = steps


    def step(self, epsilons: List[float]) -> List[float]:
        return [
            max(epsilon - step, lower_bound)
            for epsilon, step, lower_bound in zip(
                epsilons,
                self.steps,
                self.lower_bounds
            )
        ]
