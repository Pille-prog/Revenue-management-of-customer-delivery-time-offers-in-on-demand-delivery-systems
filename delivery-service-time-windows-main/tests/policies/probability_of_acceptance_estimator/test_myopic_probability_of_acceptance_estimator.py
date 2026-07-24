from lib.entities.customer import Customer
from lib.elements.time_window import TimeWindow
from lib.policies.probability_of_acceptance_estimator.myopic.myopic import (
    MyopicProbabilityOfAcceptanceEstimator)


class TestMyopicProbabilityOfAcceptanceEstimator:
    @property
    def described_object(self) -> MyopicProbabilityOfAcceptanceEstimator:
        try:
            return self._described_object
        except AttributeError:
            self._described_object = MyopicProbabilityOfAcceptanceEstimator()
            return self._described_object


    def test_estimate(self, customer: Customer, time_window: TimeWindow):
        estimation = self.described_object.estimate(customer, time_window)

        assert estimation == 1.0
