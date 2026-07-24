from lib.policies.allocator.cheapest_insertion.cheapest_insertion_allocator \
    import CheapestInsertionAllocator
from lib.state.state import State
from lib.elements.action import Action
from typing import Tuple
import numpy as np


class ExplorationCheapestInsertionAllocator(CheapestInsertionAllocator):
    def __init__(self, epsilons: Tuple[float, float, float]):
        self.epsilons = epsilons


    def get_action(self, state: State) -> Action:
        if self._choose_random_action():
            return self._get_random_action(state)
        return super().get_action(state)


    def _choose_random_action(self):
        return np.random.uniform(0, 1) < self.epsilons[0]


    def _get_random_action(self, state: State) -> Action:
        self._set_state(state)

        #if self._choose_random_postponement_action():
        #    return self._get_random_postponement_action()
        return self._get_random_assignment_action(), self.number_of_unfeasible_actions_due_to_no_vehicles, self.number_of_unfeasible_actions_due_to_large_cost, self.number_of_unfeasible_actions_due_to_other_reasons


    def _choose_random_postponement_action(self):
        return np.random.uniform(0, 1) < self.epsilons[1]


    def _get_random_postponement_action(self) -> Action:
        time_windows = self._generate_time_windows()
        time_window = np.random.choice(time_windows, 1).item()

        return Action(0.0, None, time_window, None)


    def _get_random_assignment_action(self) -> Action:
        self._cache_route_schedules()
        self._cache_route_costs()

        for time_window in sorted(
            self._generate_time_windows(), key=lambda _: np.random.rand()
        ):
            self._assign_time_window(time_window)

            for insertion in sorted(
                self._enumerate_insertions(), key=lambda _: np.random.rand()
            ):
                self._execute_insertion(insertion)
                self._assign_visit_times()

                if self._is_assignment_feasible():
                    self._undo_insertion(insertion)
                    self._deassign_visit_times()
                    self._deassign_time_window()

                    cost = self._get_allocation_immediate_cost()
                    return Action(cost, None, time_window, insertion, None, None)

                self._undo_insertion(insertion)
                self._deassign_visit_times()
            self._deassign_time_window()
