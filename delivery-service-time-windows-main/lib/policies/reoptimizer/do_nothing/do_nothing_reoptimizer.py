from lib.policies.reoptimizer.base import Reoptimizer
from lib.state.state import State


class DoNothingReoptimizer(Reoptimizer):
    def reoptimize(self, state: State):
        self._cache_cost(0.0)
