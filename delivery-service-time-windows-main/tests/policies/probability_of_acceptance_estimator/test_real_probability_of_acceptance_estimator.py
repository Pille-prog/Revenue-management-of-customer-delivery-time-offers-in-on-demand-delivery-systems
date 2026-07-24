from lib.policies.probability_of_acceptance_estimator.real.real import (
    RealProbabilityOfAcceptanceEstimator)
from lib.simulation.decision_model.logit import LogitDecisionModel
from lib.entities.customer import Customer
from lib.elements.time_window import TimeWindow


class TestRealProbabilityOfAcceptanceEstimator:
    @property
    def described_object(self) -> RealProbabilityOfAcceptanceEstimator:
        try:
            return self._described_object
        except AttributeError:
            self._described_object = RealProbabilityOfAcceptanceEstimator()
            return self._described_object


    def test_estimate(self):
        customer = Customer(0, [1.0, -1.0], 0.99)
        time_window = TimeWindow(1.0, 2.0)

        decision_model = LogitDecisionModel
        self.described_object.configurate(decision_model)

        estimation = self.described_object.estimate(customer, time_window)

        assert f"{estimation:.4f}" == "0.2689"
