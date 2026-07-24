from lib.policies.trainable_policy import TrainablePolicy
from lib.policies.parameters import PolicyParameters
from lib.policies.allocator.cheapest_insertion.exploration_cheapest_insertion_allocator \
    import ExplorationCheapestInsertionAllocator
from lib.policies.reoptimizer.cheapest_insertion \
    .exploration_urgency_cheapest_insertion_reoptimizer import \
        ExplorationUrgencyCheapestInsertionReoptimizer
from lib.policies.future_cost_estimator.vfa.model_based_vfa import \
    ModelBasedVFAFutureCostEstimator
from lib.policies.visit_times_assigner.wait_until_next_time_window \
    .wait_until_next_time_window import WaitUntilNextTimeWindowVisitTimesAssigner
from lib.policies.probability_of_acceptance_estimator.real.real import \
    RealProbabilityOfAcceptanceEstimator
from lib.policies.exploration.linear_stepper import LinearStepper
from lib.policies.state_features_extractor import STATE_FEATURES_EXTRACTORS
from .time_windows_generator import fixed_amount_time_windows_generator
from lib.policies.state_features_extractor.base import StateFeaturesExtractor
from .future_cost_estimator.experience_replay_rls import experience_replay_rls
from .exploration import INITIAL_EPSILONS, LOWER_BOUNDS, STEPS


def vfa_with_exploration_and_experience_replay_policy(simulation_parameters, state_features_extractor_version):
    state_features_extractor: StateFeaturesExtractor = \
        STATE_FEATURES_EXTRACTORS[state_features_extractor_version]()

    return TrainablePolicy(
        params = PolicyParameters(
            allocator = ExplorationCheapestInsertionAllocator(
                epsilons = INITIAL_EPSILONS
            ),
            reoptimizer = ExplorationUrgencyCheapestInsertionReoptimizer(
                epsilons = INITIAL_EPSILONS
            ),
            future_cost_estimator = ModelBasedVFAFutureCostEstimator(
                model = experience_replay_rls(state_features_extractor.dimension)
            ),
            state_features_extractor = state_features_extractor,
            time_windows_generator = fixed_amount_time_windows_generator(),
            visit_times_assigner = WaitUntilNextTimeWindowVisitTimesAssigner(),
            probability_of_acceptance_estimator = RealProbabilityOfAcceptanceEstimator(),
            simulation_parameters = simulation_parameters
        ),
        stepper = LinearStepper(
            lower_bounds = LOWER_BOUNDS,
            steps = STEPS
        )
    )
