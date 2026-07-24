from lib.entities.customer import Customer
from lib.elements.time_window import TimeWindow
from lib.policies.probability_of_acceptance_estimator.base import (
    ProbabilityOfAcceptanceEstimator)


class MyopicProbabilityOfAcceptanceEstimator(ProbabilityOfAcceptanceEstimator):
    def estimate(self, customer: Customer, time_window: TimeWindow) -> float:
        return 1.0
