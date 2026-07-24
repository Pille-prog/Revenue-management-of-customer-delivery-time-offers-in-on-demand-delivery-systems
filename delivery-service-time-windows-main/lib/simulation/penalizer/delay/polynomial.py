from lib.simulation.penalizer.base import DelayPenalizer
from typing import List


class PolynomialDelayPenalizer(DelayPenalizer):
    def __init__(self, coefficients: List[float]):
        self.coefficients = coefficients


    def penalty(self, hours_of_delay: float):
        penalization = 0
        for degree, coefficient in enumerate(self.coefficients, start=1):
            penalization += coefficient * hours_of_delay**degree
        return penalization
