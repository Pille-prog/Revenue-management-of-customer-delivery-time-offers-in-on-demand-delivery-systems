from lib.simulation.decision_model.base import DecisionModel
from lib.elements.time_window import TimeWindow
from typing import List
import numpy as np


class LogitDecisionModel(DecisionModel):
    def utility(self, corrected_time_window: TimeWindow) -> float:
        features = self.features(corrected_time_window)

        return 1 / (1 + np.exp(- self.betas[0] - self.betas[1] * features[0]))


    @classmethod
    def features(cls, time_window: TimeWindow) -> List[float]:
        return [time_window.end]
