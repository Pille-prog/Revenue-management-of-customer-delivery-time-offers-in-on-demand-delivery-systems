from lib.entities.customer import Customer
from lib.elements.time_window import TimeWindow
from lib.policies.probability_of_acceptance_estimator.base import (
    ProbabilityOfAcceptanceEstimator)


class RealProbabilityOfAcceptanceEstimator(ProbabilityOfAcceptanceEstimator):
    def estimate(
        self,
        customer: Customer,
        corrected_time_window: TimeWindow
    ) -> float:
        decision_model_for_customer = self.decision_model.for_customer(customer)
        
        dm = self.decision_model.for_customer(customer)

        #print(">> DecisionModel concreto:", type(dm), "– módulo:", dm.__class__.__module__)
        return decision_model_for_customer.utility(
            corrected_time_window
        )
    
    def estimate_with_mean_betas(self,customer: Customer,corrected_time_window: TimeWindow,beta_0_mean: float,beta_1_mean: float) -> float:
        decision_model_for_customer = self.decision_model.for_customer(customer)
        
        dm = self.decision_model.for_customer(customer)

        return decision_model_for_customer.utility_with_mean_betas(
            corrected_time_window,
            beta_0_mean,
            beta_1_mean
        )
