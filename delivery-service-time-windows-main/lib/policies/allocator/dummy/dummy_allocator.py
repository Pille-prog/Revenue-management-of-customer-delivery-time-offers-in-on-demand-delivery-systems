from lib.policies.allocator.base import Allocator
from lib.state.state import State
from lib.elements.action import Action


class DummyAllocator(Allocator):
    def get_action(self, state: State) -> Action:
        self._set_state(state)

        self._cache_route_schedules()
        self._cache_route_costs()

        for time_window in self._generate_time_windows():
            self._assign_time_window(time_window)

            for insertion in self._enumerate_insertions():
                self._execute_insertion(insertion)
                self._assign_visit_times()

                if self._is_assignment_feasible():
                    immediate_cost = self._get_allocation_immediate_cost()
                    future_cost = self._get_allocation_future_cost()
                    schedule = self._get_insertion_route_schedule(insertion)

                    self._deassign_visit_times()
                    self._undo_insertion(insertion)
                    self._deassign_time_window()

                    return Action(
                        immediate_cost,
                        immediate_cost + future_cost,
                        time_window,
                        insertion
                    )

                self._undo_insertion(insertion)
                self._deassign_visit_times()
            self._deassign_time_window()
