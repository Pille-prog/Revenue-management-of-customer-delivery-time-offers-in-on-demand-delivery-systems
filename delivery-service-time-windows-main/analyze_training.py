from lib.platform.training_platform import TrainingPlatform
from lib.simulation.parameters import SimulationParameters
from lib.simulation.decision_model.logit import LogitDecisionModel
from lib.simulation.penalizer.base import Penalizer
from lib.simulation.penalizer.delay.linear import LinearDelayPenalizer
from lib.simulation.penalizer.rejection.constant import \
    ConstantRejectionPenalizer
from lib.simulation.travel_times_calculator.euclidean import \
    EuclideanDistanceTravelTimesCalculator
from lib.policies.trainable_policy import TrainablePolicy
from lib.policies.policy import Policy
from lib.policies.parameters import PolicyParameters
from lib.policies.allocator.cheapest_insertion.exploration_cheapest_insertion_allocator \
    import ExplorationCheapestInsertionAllocator
from lib.policies.allocator.cheapest_insertion.\
    no_postponement_cheapest_insertion_allocator \
    import NoPostponementCheapestInsertionAllocator
from lib.policies.reoptimizer.do_nothing.do_nothing_reoptimizer import \
    DoNothingReoptimizer
from lib.policies.reoptimizer.cheapest_insertion \
    .urgency_cheapest_insertion_reoptimizer import \
        UrgencyCheapestInsertionReoptimizer
from lib.policies.future_cost_estimator.vfa.model_based_vfa import \
    ModelBasedVFAFutureCostEstimator
from lib.policies.model.rls import RLS
from lib.policies.model.experience_replay_rls import ExperienceReplayRLS
from lib.policies.time_windows_generator.fixed_amount.fixed_amount import \
    FixedAmountTimeWindowsGenerator
from lib.policies.visit_times_assigner.wait_until_next_time_window \
    .wait_until_next_time_window import WaitUntilNextTimeWindowVisitTimesAssigner
from lib.policies.probability_of_acceptance_estimator.real.real import \
    RealProbabilityOfAcceptanceEstimator
from lib.policies.future_cost_estimator.myopic.myopic import \
    MyopicFutureCostEstimator
from lib.policies.state_features_extractor.v1 import StateFeaturesExtractorV1 \
    as StateFeaturesExtractor
from lib.stats.stats import Stats
import json
from pathlib import Path
from collections import defaultdict


EXPERIMENT = 2
REALIZATIONS = list(range(50))
EPOCHS = list(range(20))

TRAVEL_TIME_PONDERATOR = 0.15
REJECTION_PENALTY_PONDERATOR = 3.0

REALIZATIONS_DIR = f"../DSTW-input-files/realizations/{EXPERIMENT}"
PARAMETERS_DIR = f"../DSTW-input-files/parameters/{EXPERIMENT}"


def get_simulation_parameters():
    return SimulationParameters(
        decision_model = LogitDecisionModel,
        penalizer = Penalizer(
            rejection_penalizer=ConstantRejectionPenalizer(
                penalization = REJECTION_PENALTY_PONDERATOR
            ),
            delay_penalizer=LinearDelayPenalizer(
                penalization_per_hour = 1.0
            )
        ),
        travel_times_calculator = EuclideanDistanceTravelTimesCalculator(
            TRAVEL_TIME_PONDERATOR
        )
    )


def get_policy_parameters(simulation_parameters):
    return PolicyParameters(
        allocator = ExplorationCheapestInsertionAllocator([0.15, 1.0]),
        # allocator = CheapestInsertionAllocator(),
        reoptimizer = UrgencyCheapestInsertionReoptimizer(),
        future_cost_estimator = ModelBasedVFAFutureCostEstimator(
            model = ExperienceReplayRLS(
                number_of_features = 6,
                epsilon = 0.00001,
                _lambda = 0.9999,
                buffer_size = 96 * 20,
                sample_size = 96
            )
            # model = RLS(
            #     number_of_features = 6,
            #     epsilon = 0.1,
            #     _lambda = 0.9999,
            # )
        ),
        state_features_extractor = StateFeaturesExtractor(),
        time_windows_generator = FixedAmountTimeWindowsGenerator(
            number_of_windows = 3,
            window_width = 1.0,
            window_offset = 1.0,
            end_of_service_time = 24.0
        ),
        visit_times_assigner = WaitUntilNextTimeWindowVisitTimesAssigner(),
        probability_of_acceptance_estimator = RealProbabilityOfAcceptanceEstimator(),
        simulation_parameters = simulation_parameters
    )


def get_stats():
    return Stats()


def get_platform():
    return TrainingPlatform(state_features_extractor = StateFeaturesExtractor())


def get_policy(policy_parameters):
    return TrainablePolicy(policy_parameters)


def get_semi_myopic_policy(simulation_parameters):
    return Policy(
        PolicyParameters(
            allocator = NoPostponementCheapestInsertionAllocator(),
            reoptimizer = DoNothingReoptimizer(),
            future_cost_estimator = MyopicFutureCostEstimator(),
            state_features_extractor = None,
            time_windows_generator = FixedAmountTimeWindowsGenerator(
                number_of_windows = 3,
                window_width = 1.0,
                window_offset = 1.0,
                end_of_service_time = 24.0
            ),
            visit_times_assigner = WaitUntilNextTimeWindowVisitTimesAssigner(),
            probability_of_acceptance_estimator = RealProbabilityOfAcceptanceEstimator(),
            simulation_parameters = simulation_parameters
        )
    )


def filter_parameters(*conditions):
    realizations = []
    for _file in Path(PARAMETERS_DIR).glob('*'):
        with open(f"{PARAMETERS_DIR}/{_file.name}") as file:
            params = json.load(file)

        if all(condition(params) for condition in conditions):
            realizations.append(int(_file.stem))

    return sorted(realizations)


def congestion_is_equal_to(congestion):
    def meets_condition(params):
        demand = params["requests"]["arrival_rate"]
        supply = params["drivers"]["arrival_rate"] * \
                 params["drivers"]["length_of_stay"]["mean"]
        return demand / supply == congestion
    return meets_condition


def length_of_stay_is_equal_to(length_of_stay):
    def meets_condition(params):
        return params["drivers"]["length_of_stay"]["mean"] == length_of_stay
    return meets_condition


def get_percentage_gap(value, benchmark):
    return (value - benchmark) / benchmark


# INSTANCES = filter_parameters(
#     congestion_is_equal_to(1.0),
#     length_of_stay_is_equal_to(2.0)
# )

INSTANCES = [11]


if __name__ == "__main__":
    simulation_parameters = get_simulation_parameters()
    policy_parameters = get_policy_parameters(simulation_parameters)

    stats = get_stats()
    platform = get_platform()
    policy = get_policy(policy_parameters)

    semi_myopic_policy = get_semi_myopic_policy(simulation_parameters)

    incumbents, benchmarks, best_gaps, last_gaps = {}, {}, {}, {}

    for instance in INSTANCES:
        print(f"INSTANCE [{instance}]\n")

        with open(f"{PARAMETERS_DIR}/{instance}.json") as file:
            params = json.load(file)

        print("PARAMETERS:")
        print(f"- Requests arrival rate: {params['requests']['arrival_rate']}")
        print(f"- Drivers arrival rate: {params['drivers']['arrival_rate']}")
        print(f"- Drivers LOS: {params['drivers']['length_of_stay']['mean']}\n")

        for realization in REALIZATIONS:
            path = f"{REALIZATIONS_DIR}/{instance}/{realization}.txt"

            platform.load_realization(path)
            platform.simulate(simulation_parameters, stats, semi_myopic_policy)

            kpis = stats.kpis_to_json()

            print(f"BENCHMARK - Realization [{realization}]:")
            print(f'- Cost: {platform.cost:.2f}')
            print(f'- Occupation: {kpis["Occupation"]:.2f}\n')

            benchmarks[instance, realization] = platform.cost
            incumbents[instance, realization] = float('inf')
            best_gaps[instance, realization] = float('inf')
        print("---------\n")

    for epoch in EPOCHS:
        for instance in INSTANCES:
            print(f"INSTANCE [{instance}]\n")

            for realization in REALIZATIONS:
                print(f"*********\n\nREALIZATION [{realization}]\n")

                incumbents[instance, realization] = float('inf')

                print(f"---------\n\nEPOCH [{epoch}]\n")

                platform.load_realization(path)
                platform.simulate(simulation_parameters, stats, policy)

                kpis = stats.kpis_to_json()

                print(f'- Cost: {platform.cost:.2f}')
                print(f'- Occupation: {kpis["Occupation"]:.2f}')
                print(f'- Fraction of postponements: {kpis["Fraction of postponements"]:.2f}')
                try:
                    print(f'- Avg postponement TW offered: {kpis["Average postponement time window offered"]:.2f}')
                    print(f'- Avg time requests remain unassigned: {kpis["Average time postponed requests remain unassigned"]:.2f}\n')
                except KeyError:
                    print()

                incumbents[instance, realization] = min(
                    platform.cost,
                    incumbents[instance, realization]
                )

                last_gaps[instance, realization] = get_percentage_gap(
                    platform.cost,
                    benchmarks[instance, realization]
                )

                best_gaps[instance, realization] = min(
                    best_gaps[instance, realization],
                    get_percentage_gap(
                        incumbents[instance, realization],
                        benchmarks[instance, realization]
                    )
                )

                print(f"GAP: {last_gaps[instance, realization] * 100:.2f}%")
                print(f"INCUMBENT: {incumbents[instance, realization]:.2f}")
                print(f"BEST GAP: {best_gaps[instance, realization] * 100:.2f}%\n")

                X, y = platform.training_pairs
                policy.train(X, y)

                print(f"{[round(p, 2) for p in policy.parameters]}\n")
            print("#########\n")

    best_instance_gaps = defaultdict(list)
    for (instance, _), gap in best_gaps.items():
        best_instance_gaps[instance].append(gap)

    print("AVERAGE BEST GAPS: ")
    for instance, gaps in best_instance_gaps.items():
        print(f"- {instance} -> {(sum(gaps) / len(gaps)) * 100:.2f}%")
    print()

    last_instance_gaps = defaultdict(list)
    for (instance, _), gap in last_gaps.items():
        last_instance_gaps[instance].append(gap)

    print("AVERAGE LAST GAPS: ")
    for instance, gaps in last_instance_gaps.items():
        print(f"- {instance} -> {(sum(gaps) / len(gaps)) * 100:.2f}%")
