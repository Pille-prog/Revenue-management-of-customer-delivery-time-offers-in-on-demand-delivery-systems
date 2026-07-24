from lib.policies.trainable_policy import TrainablePolicy
from lib.policies.parameters import PolicyParameters
from lib.policies.allocator.cheapest_insertion.cheapest_insertion_allocator \
    import CheapestInsertionAllocator
from lib.policies.reoptimizer.cheapest_insertion \
    .urgency_cheapest_insertion_reoptimizer import \
        UrgencyCheapestInsertionReoptimizer
from lib.policies.future_cost_estimator.vfa.model_based_vfa import \
    ModelBasedVFAFutureCostEstimator
from lib.policies.model.rls import RLS
from lib.policies.time_windows_generator.fixed_amount.fixed_amount import \
    FixedAmountTimeWindowsGenerator
from lib.policies.visit_times_assigner.wait_until_next_time_window \
    .wait_until_next_time_window import WaitUntilNextTimeWindowVisitTimesAssigner
from lib.policies.probability_of_acceptance_estimator.real.real import \
    RealProbabilityOfAcceptanceEstimator
from lib.policies.state_features_extractor import STATE_FEATURES_EXTRACTORS
from lib.policies.state_features_extractor.base import StateFeaturesExtractor
from .time_windows_generator import fixed_amount_time_windows_generator
from lib.policies.reoptimizer.do_nothing.do_nothing_reoptimizer import DoNothingReoptimizer


#Construye y devuelve un objeto que es una clase llamado TrainablePolicy.
#Allocator: Cómo decide dónde insertar el pedido en la ruta
#reoptimizer: Cómo reajusta las rutas si es necesario (UrgencyCheapestInsertionReoptimizer).
#future_cost_estimator: Cómo estima los costos futuros (ModelBasedVFAFutureCostEstimator usando RLS).
#state_features_extractor: Cómo extrae características del estado para la función de valor.
#time_windows_generator: ⚠ Cómo genera las ventanas de tiempo ofrecidas (en este caso: FixedAmountTimeWindowsGenerator).
#visit_times_assigner: Cómo asigna los tiempos de visita.
#probability_of_acceptance_estimator: Cómo estima la probabilidad de aceptación del cliente.


def vfa_policy(simulation_parameters, state_features_extractor_version):
    state_features_extractor: StateFeaturesExtractor = \
        STATE_FEATURES_EXTRACTORS[state_features_extractor_version]()

    return TrainablePolicy(
        params = PolicyParameters(
            allocator = CheapestInsertionAllocator(),
            reoptimizer = DoNothingReoptimizer(),
            future_cost_estimator = ModelBasedVFAFutureCostEstimator(
                model = RLS(
                    number_of_features = state_features_extractor.dimension,
                    epsilon = 0.000001,
                    _lambda = 0.9999,
                )
            ),
            state_features_extractor = state_features_extractor,
            time_windows_generator = fixed_amount_time_windows_generator(),
            visit_times_assigner = WaitUntilNextTimeWindowVisitTimesAssigner(),
            probability_of_acceptance_estimator = RealProbabilityOfAcceptanceEstimator(),
            simulation_parameters = simulation_parameters
        )
    )
