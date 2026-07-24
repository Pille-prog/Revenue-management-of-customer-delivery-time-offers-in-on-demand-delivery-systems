from lib.policies.future_cost_estimator.base import FutureCostEstimator
from lib.policies.visit_times_assigner.base import VisitTimesAssigner
from lib.simulation.penalizer.base import Penalizer
from lib.policies.state_features_extractor.base import StateFeaturesExtractor
# from lib.policies.parameters import PolicyParameters


class ReoptimizerParameters:
    def __init__(
        self,
        future_cost_estimator: FutureCostEstimator,
        state_features_extractor: StateFeaturesExtractor,
        visit_times_assigner: VisitTimesAssigner,
        penalizer: Penalizer,
        driver_capacities: int
    ):
        self.future_cost_estimator = future_cost_estimator
        self.state_features_extractor = state_features_extractor
        self.visit_times_assigner = visit_times_assigner
        self.penalizer = penalizer
        self.driver_capacities = driver_capacities


    @classmethod
    def from_policy_parameters(cls, params):
        return cls(
            params.future_cost_estimator,
            params.state_features_extractor,
            params.visit_times_assigner,
            params.simulation_parameters.penalizer,
            params.simulation_parameters.driver_capacities
        )
