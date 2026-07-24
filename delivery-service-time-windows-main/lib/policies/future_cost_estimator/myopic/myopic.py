from lib.state.state import State
from lib.policies.future_cost_estimator.base import FutureCostEstimator


class MyopicFutureCostEstimator(FutureCostEstimator):
    def estimate_state_cost(self, state: State) -> float:
        return 0.0
