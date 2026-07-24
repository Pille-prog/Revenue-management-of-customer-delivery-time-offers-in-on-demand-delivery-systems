from lib.policies.policy import Policy
from lib.policies.parameters import PolicyParameters
from lib.policies.allocator.cheapest_insertion.\
    no_postponement_cheapest_insertion_allocator \
    import NoPostponementCheapestInsertionAllocator
from lib.policies.reoptimizer.do_nothing.do_nothing_reoptimizer import \
    DoNothingReoptimizer
from lib.policies.future_cost_estimator.myopic.myopic import \
    MyopicFutureCostEstimator
from lib.policies.time_windows_generator.fixed_amount.fixed_amount import \
    FixedAmountTimeWindowsGenerator
from lib.policies.visit_times_assigner.wait_until_next_time_window \
    .wait_until_next_time_window import WaitUntilNextTimeWindowVisitTimesAssigner
from lib.policies.probability_of_acceptance_estimator.myopic.myopic import \
    MyopicProbabilityOfAcceptanceEstimator
from .time_windows_generator import fixed_amount_time_windows_generator



def myopic_policy(simulation_parameters, *args):
    return Policy(
        PolicyParameters(
            allocator = NoPostponementCheapestInsertionAllocator(),
            reoptimizer = DoNothingReoptimizer(),
            future_cost_estimator = MyopicFutureCostEstimator(),
            state_features_extractor = None,
            time_windows_generator = fixed_amount_time_windows_generator(),
            visit_times_assigner = WaitUntilNextTimeWindowVisitTimesAssigner(),
            probability_of_acceptance_estimator = MyopicProbabilityOfAcceptanceEstimator(),
            simulation_parameters = simulation_parameters
        )
    )
