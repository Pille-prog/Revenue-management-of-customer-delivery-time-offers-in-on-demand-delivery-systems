from lib.policies.allocator.base import Allocator
from lib.state.state import State
from lib.elements.action import Action
from typing import List
#from lib.stats.stats import Stats


class NoPostponementCheapestInsertionAllocator(Allocator):
    def get_action(self, state: State) -> Action:
        No_vehicles = len(state.drivers)
        Better_rejection_cost = 0
        Z = 0
        self.number_of_unfeasible_actions_due_to_no_vehicles = 0
        self.number_of_unfeasible_actions_due_to_large_cost = 0
        self.number_of_unfeasible_actions_due_to_other_reasons = 0
        self._set_state(state)

        self._cache_route_schedules()
        self._cache_route_costs()

        actions: List[Action] = []

        pre_decision_future_cost = self._get_allocation_future_cost()
        rejection_penalty = self.simulation_parameters.penalizer \
            .rejection_penalty(self.state.request)
        rejection_state_cost = rejection_penalty + pre_decision_future_cost
        #print("route plan before taking action", self.state.route_plan)

        for time_window in self._generate_time_windows():
            

            #print("Time window:", time_window)
            #cont += 1
            #prob = self.probability_of_acceptance_estimator.estimate(
            #        self.state.request.customer,
            #        time_window.corrected_by_time(self.state.time)
            #    )
            
            mean_beta_0, mean_beta_1 = self.state.get_mean_betas()

            prob = self.probability_of_acceptance_estimator.estimate_with_mean_betas(
                    self.state.request.customer,
                    time_window.corrected_by_time(self.state.time),
                    mean_beta_0,
                    mean_beta_1
                )
            #print("prob aceptación", prob, "Length TW", time_window.end- time_window.beginning, "TW beginning", time_window.beginning, "TW end", time_window.end, "State Time", self.state.time)
            #print("Diferencia de ventana de tiempo:", time_window.end - time_window.beginning, "Probabilidad de aceptación:", prob)
            
            self._assign_time_window(time_window)

            for insertion in self._enumerate_insertions():
                self._execute_insertion(insertion)
                self._assign_visit_times()

                if self._is_assignment_feasible():
                    #Depuración para ver los travel times.
                    immediate_cost, delay_cost, travel_time_cost = self._get_allocation_immediate_cost()
                    post_decision_future_cost = self._get_allocation_future_cost()
                    schedule = self._get_insertion_route_schedule(insertion)

                    acceptance_state_cost = immediate_cost + post_decision_future_cost
                    Better_rejection_cost = 1

                    if acceptance_state_cost < rejection_state_cost:
                        
                        expected_cost = (1 - prob) * rejection_state_cost + prob * acceptance_state_cost
                        #print("Tiempo estado pre elegir acción", self.state.time)
                        #print("TW", time_window, "expected_cost", expected_cost)


                        action = Action(
                            immediate_cost,
                            delay_cost,
                            travel_time_cost,
                            expected_cost,
                            time_window,
                            insertion
                        )
                        actions.append(action)

                self._undo_insertion(insertion)
                self._deassign_visit_times()
            self._deassign_time_window()
        #print("Numero de ventanas de tiempo generadas:", cont)
        
        if len(actions) == 0:
            if No_vehicles == 0:
                self.number_of_unfeasible_actions_due_to_no_vehicles = 1
            elif Better_rejection_cost == 1:
                self.number_of_unfeasible_actions_due_to_large_cost = 1
            else:
                self.number_of_unfeasible_actions_due_to_other_reasons = 1

            #print("No vehicles", self.number_of_unfeasible_actions_due_to_no_vehicles, "Better rejection cost", Better_rejection_cost, "Other reasons", self.number_of_unfeasible_actions_due_to_other_reasons)
        #    print("It preffered not to oferr a insertion due to feasibility or large cost")
            #print("tiempo estado pos elegir acción", self.state.time)
            return None, self.number_of_unfeasible_actions_due_to_no_vehicles, self.number_of_unfeasible_actions_due_to_large_cost, self.number_of_unfeasible_actions_due_to_other_reasons

        x = min(
            actions,
            key=lambda action: action.expected_cost   # closer TWs are preferred
        )

        return x, self.number_of_unfeasible_actions_due_to_no_vehicles, self.number_of_unfeasible_actions_due_to_large_cost, self.number_of_unfeasible_actions_due_to_other_reasons
