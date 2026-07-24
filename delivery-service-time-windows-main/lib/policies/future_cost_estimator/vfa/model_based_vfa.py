from lib.state.state import State
from lib.policies.future_cost_estimator.trainable_future_cost_estimator \
    import TrainableFutureCostEstimator
from lib.policies.model.base import Model
from typing import List


class ModelBasedVFAFutureCostEstimator(TrainableFutureCostEstimator):
    # Estima el costo del estado en base a lo features.
    def estimate_state_cost(self, state: State) -> float:
        state_features = self._extract_state_features(state)

        return self.model.predict(state_features)


    def _extract_state_features(self, state: State) -> List[float]:
        return self.state_features_extractor.extract(state)
