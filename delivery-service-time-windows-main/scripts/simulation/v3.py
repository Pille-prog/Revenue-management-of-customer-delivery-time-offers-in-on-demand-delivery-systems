from lib.simulation.parameters import SimulationParameters
from lib.simulation.decision_model.logit import LogitDecisionModel
from lib.simulation.penalizer.base import Penalizer
from lib.simulation.penalizer.delay.polynomial import PolynomialDelayPenalizer
from lib.simulation.penalizer.rejection.constant import \
    ConstantRejectionPenalizer
from lib.simulation.travel_times_calculator.euclidean import \
    EuclideanDistanceTravelTimesCalculator


HOURS_OF_DELAY_EQUIVALENT_TO_REJECTION = 2.0


def simulation_parameters():
    return SimulationParameters(
        decision_model = LogitDecisionModel,
        penalizer = Penalizer(
            rejection_penalizer=ConstantRejectionPenalizer(
                penalization = 1.0
            ),
            delay_penalizer=PolynomialDelayPenalizer(
                coefficients = [0, 1/HOURS_OF_DELAY_EQUIVALENT_TO_REJECTION**2]
            )
        ),
        travel_times_calculator = EuclideanDistanceTravelTimesCalculator(1/20, 5/60),
        driver_capacities=4
    )
