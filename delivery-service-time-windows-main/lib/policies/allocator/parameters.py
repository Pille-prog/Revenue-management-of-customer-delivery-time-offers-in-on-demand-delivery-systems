from lib.policies.future_cost_estimator.base import FutureCostEstimator
from lib.policies.time_windows_generator.base import TimeWindowsGenerator
from lib.policies.visit_times_assigner.base import VisitTimesAssigner
from lib.policies.probability_of_acceptance_estimator.base import (
    ProbabilityOfAcceptanceEstimator)
from lib.simulation.parameters import SimulationParameters
from lib.policies.state_features_extractor.base import StateFeaturesExtractor
# from lib.policies.parameters import PolicyParameters


class AllocatorParameters:
    def __init__(
        self, 
        future_cost_estimator: FutureCostEstimator,
        state_features_extractor: StateFeaturesExtractor,
        time_windows_generator: TimeWindowsGenerator,
        visit_times_assigner: VisitTimesAssigner,
        probability_of_acceptance_estimator: ProbabilityOfAcceptanceEstimator,
        simulation_parameters: SimulationParameters
    ):
        self.future_cost_estimator = future_cost_estimator
        self.state_features_extractor = state_features_extractor
        self.time_windows_generator = time_windows_generator
        self.visit_times_assigner = visit_times_assigner
        self.probability_of_acceptance_estimator = probability_of_acceptance_estimator
        self.simulation_parameters = simulation_parameters


    @classmethod
    def from_policy_parameters(cls, params):
        return cls(
            params.future_cost_estimator,
            params.state_features_extractor,
            params.time_windows_generator,
            params.visit_times_assigner,
            params.probability_of_acceptance_estimator,
            params.simulation_parameters
        )
