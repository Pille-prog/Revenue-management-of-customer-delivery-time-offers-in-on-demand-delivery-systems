from lib.simulation.decision_model.base import DecisionModel
from lib.simulation.penalizer.base import Penalizer
from lib.simulation.travel_times_calculator.base import TravelTimesCalculator


class SimulationParameters:
    def __init__(
        self,
        decision_model: DecisionModel,
        penalizer: Penalizer,
        travel_times_calculator: TravelTimesCalculator
    ):
        self.decision_model = decision_model
        self.penalizer = penalizer
        self.travel_times_calculator = travel_times_calculator
