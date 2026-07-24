from lib.state.state import State
from lib.policies.future_cost_estimator.myopic.myopic import MyopicFutureCostEstimator


class TestMyopicFutureCostEstimator:
    @property
    def described_object(self) -> MyopicFutureCostEstimator:
        try:
            return self._described_object
        except AttributeError:
            self._described_object = MyopicFutureCostEstimator()
            return self._described_object


    def test_estimate_state_cost(self):
        initial_state = State.initial()

        estimation = self.described_object.estimate_state_cost(initial_state)

        assert estimation == 0.0
