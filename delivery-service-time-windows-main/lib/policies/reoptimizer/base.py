from lib.policies.reoptimizer.parameters import ReoptimizerParameters
from lib.state.state import State


class Reoptimizer:
    def reoptimize(self, state: State):
        raise NotImplementedError


    def configurate(self, params: ReoptimizerParameters):
        self.future_cost_estimator = params.future_cost_estimator
        self.visit_times_assigner = params.visit_times_assigner
        self.penalizer = params.penalizer
        self.driver_capacities = params.driver_capacities

        self.future_cost_estimator.configurate(
            params.state_features_extractor
        )


    def return_and_reset_cached_cost(self) -> float:
        cost = self.cached_cost
        self.cached_cost = 0

        return cost


    def _cache_cost(self, cost: float):
        self.cached_cost = cost


    def _set_state(self, state: State):
        self.state = state
