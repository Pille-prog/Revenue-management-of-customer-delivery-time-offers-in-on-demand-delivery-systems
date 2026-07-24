from lib.state.state import State
from lib.policies.state_features_extractor.base import StateFeaturesExtractor


class FutureCostEstimator:
    def estimate_state_cost(self, state: State) -> float:
        raise NotImplementedError


    def configurate(self, state_features_extractor: StateFeaturesExtractor):
        self.state_features_extractor = state_features_extractor
