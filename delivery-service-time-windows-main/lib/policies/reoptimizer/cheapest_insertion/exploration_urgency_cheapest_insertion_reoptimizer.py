from .urgency_cheapest_insertion_reoptimizer import \
    UrgencyCheapestInsertionReoptimizer
from lib.state.state import State
from lib.elements.action import Action
from typing import List, Tuple, Iterator, TypeVar
import numpy as np

T = TypeVar('T')

REQUESTS_CUTOFF_TIME = 16.0


class ExplorationUrgencyCheapestInsertionReoptimizer(UrgencyCheapestInsertionReoptimizer):
    def __init__(self, epsilons: Tuple[float, float, float]):
        self.epsilons = epsilons


    def _choose_action(self, actions: List[Action]) -> Action:
        self.chose_random_action = False

        if self._should_choose_random_action():
            self.chose_random_action = True
            return self._choose_random_action(actions)

        return super()._choose_action(actions)


    def _should_choose_random_action(self):
        return (self.state.time < REQUESTS_CUTOFF_TIME) and \
               (np.random.uniform(0, 1) < self.epsilons[2])


    def _choose_random_action(self, actions: List[Action]) -> Action:
        return min(actions, key=lambda _: np.random.rand())


    def _should_execute_action(self, action: Action) -> bool:
        return (action.expected_cost < 0) or \
               (self.state.time >= REQUESTS_CUTOFF_TIME) or \
               (not self.chose_random_action)
