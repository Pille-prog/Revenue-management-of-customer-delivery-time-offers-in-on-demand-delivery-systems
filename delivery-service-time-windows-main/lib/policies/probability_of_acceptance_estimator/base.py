from lib.entities.customer import Customer
from lib.elements.time_window import TimeWindow
from lib.simulation.decision_model.base import DecisionModel


class ProbabilityOfAcceptanceEstimator:
    def __init__(self):
        self.decision_model = DecisionModel


    def estimate(self, customer: Customer, corrected_time_window: TimeWindow) -> float:
        raise NotImplementedError


    def configurate(self, decision_model: DecisionModel):
        self.decision_model = decision_model
    
    def estimate_with_mean_betas(self,customer: Customer,corrected_time_window: TimeWindow,beta_0_mean: float,beta_1_mean: float) -> float:
        raise NotImplementedError