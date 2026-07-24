from lib.simulation.decision_model.base import DecisionModel
from lib.elements.time_window import TimeWindow
from typing import List
import numpy as np


class LogitDecisionModel(DecisionModel):
    def utility(self, corrected_time_window: TimeWindow) -> float:
        features = self.features(corrected_time_window)
        #print("TW", corrected_time_window, "prob", 1 / (1 + np.exp(- self.betas[0] - self.betas[1]/2 * features[0] - self.betas[1]/2 * features[1])))
        #print("TW", corrected_time_window, "prob", 1 / (1 + np.exp(- self.betas[0] - self.betas[1] * features[0])))
        #return 1
        #print("tw", corrected_time_window.end - corrected_time_window.beginning, "prob acceptance", 1 / (1 + np.exp(- self.betas[0] - self.betas[1] * features[0]/1.5)) )
        #print("Betas con cliente", "TW", corrected_time_window, "prob", 1 / (1 + np.exp(- self.betas[0] - self.betas[1] * features[0])), "using mean betas", self.betas[0], self.betas[1])
        #print("window width", features[1], "prob:", 1 / (1 + np.exp(- self.betas[0] - self.betas[1] * features[0])))
        return 1 / (1 + np.exp(- self.betas[0] - self.betas[1] * features[0])) # - self.betas[1] * features[1]))


    @classmethod
    def features(cls, time_window: TimeWindow) -> List[float]:
        width = time_window.end - time_window.beginning
        return [time_window.end, width]
    
    def utility_with_mean_betas(self, corrected_time_window: TimeWindow, beta_0_mean: float, beta_1_mean: float) -> float:
        features = self.features(corrected_time_window)
        #print("Betas promedio", "TW", corrected_time_window, "prob", 1 / (1 + np.exp(- beta_0_mean - beta_1_mean * features[0])), "using mean betas", beta_0_mean, beta_1_mean)
        return 1 / (1 + np.exp(- beta_0_mean - beta_1_mean * features[0]))
