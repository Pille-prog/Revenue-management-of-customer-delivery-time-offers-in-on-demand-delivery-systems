from typing import List


class Stepper:
    def __init__(self, lower_bounds: List[float]):
        self.lower_bounds = lower_bounds


    def step(self, *args):
        raise NotImplementedError
