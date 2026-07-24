from lib.entities.customer import Customer
from lib.elements.time_window import TimeWindow
from typing import List


class DecisionModel:
    def __init__(self, betas):
        self.betas = betas


    @classmethod
    def for_customer(cls, customer: Customer):
        return cls(customer.betas)


    def utility(self, corrected_time_window: TimeWindow) -> float:
        raise NotImplementedError


    @classmethod
    def features(cls, corrected_time_window: TimeWindow) -> List[float]:
        raise NotImplementedError
    
    def utility_with_mean_betas(self, corrected_time_window: TimeWindow, beta_0_mean: float, beta_1_mean: float) -> float:
        raise NotImplementedError
