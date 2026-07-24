from lib.policies.trainable_policy import TrainablePolicy
from lib.policies.parameters import PolicyParameters
from lib.policies.allocator.cheapest_insertion.cheapest_insertion_allocator \
    import CheapestInsertionAllocator
from lib.policies.reoptimizer.cheapest_insertion \
    .urgency_cheapest_insertion_reoptimizer import \
        UrgencyCheapestInsertionReoptimizer
from lib.policies.future_cost_estimator.vfa.model_based_vfa import \
    ModelBasedVFAFutureCostEstimator
from lib.policies.model.experience_replay_rls import ExperienceReplayRLS
from lib.policies.visit_times_assigner.wait_until_next_time_window \
    .wait_until_next_time_window import WaitUntilNextTimeWindowVisitTimesAssigner
from lib.policies.probability_of_acceptance_estimator.real.real import \
    RealProbabilityOfAcceptanceEstimator
from lib.policies.state_features_extractor import STATE_FEATURES_EXTRACTORS
from .time_windows_generator import fixed_amount_time_windows_generator
from lib.policies.state_features_extractor.base import StateFeaturesExtractor
from .future_cost_estimator.experience_replay_rls import experience_replay_rls


def vfa_with_experience_replay_policy(simulation_parameters, state_features_extractor_version):
    state_features_extractor: StateFeaturesExtractor = \
        STATE_FEATURES_EXTRACTORS[state_features_extractor_version]()

    return TrainablePolicy(
        params = PolicyParameters(
            allocator = CheapestInsertionAllocator(),
            reoptimizer = UrgencyCheapestInsertionReoptimizer(),
            future_cost_estimator = ModelBasedVFAFutureCostEstimator(
                model = experience_replay_rls(state_features_extractor.dimension)
            ),
            state_features_extractor = state_features_extractor,
            time_windows_generator = fixed_amount_time_windows_generator(),
            visit_times_assigner = WaitUntilNextTimeWindowVisitTimesAssigner(),
            probability_of_acceptance_estimator = RealProbabilityOfAcceptanceEstimator(),
            simulation_parameters = simulation_parameters
        )
    )
