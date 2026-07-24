from lib.policies.allocator.base import Allocator
from lib.state.state import State
from lib.elements.action import Action
from typing import List

#Hereda de allocator
#Esta clase solo se utiliza cuando llega un request.
class CheapestInsertionAllocator(Allocator):
    def get_action(self, state: State) -> Action:
        No_vehicles = len(state.drivers)
        Better_rejection_cost = 0
        Z = 0
        self.number_of_unfeasible_actions_due_to_no_vehicles = 0
        self.number_of_unfeasible_actions_due_to_large_cost = 0
        self.number_of_unfeasible_actions_due_to_other_reasons = 0

        #print("Maximum driver conecction time: ", state.get_driver_max_connection_time())
        #print("Mean betas in allocator before setting state:", state.get_mean_betas())

        

        #print("Mean betas in allocator before setting state:", state.get_mean_betas())

        self._set_state(state)
        self.state.vehicle_inserted = None
        self.state.Client_Accepted_TW = 0
    
        #guardamos la ruta vista en el estado que está separada por driver id y ruta. route_schedules tiene los tiempos asociados a cada parada.
        self._cache_route_schedules()
        #Guarda los costos de ruta
        self._cache_route_costs()
        #Son diccionarios con id del conductor y rutas.

        actions: List[Action] = []
        
        #Guardamos el valor del costo pre decisión en base a la función de aproximación. Esta predicción lo hace con el modelo RLS. Donde multiplica los pesos con los features.
        pre_decision_future_cost = self._get_allocation_future_cost()

        #Calcula el penalty de ser rechazado.
        rejection_penalty = self.simulation_parameters.penalizer \
            .rejection_penalty(self.state.request)
        
        #Costo de que rechazen el pedido es el valor predicho + costo de ser rechazado.
        rejection_state_cost = (rejection_penalty) + pre_decision_future_cost


        for time_window in self._generate_time_windows():
            #Se calcula la probabilidad de que cada cliente acepte esa ventana de tiempo.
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
        
            
            #Yo agregué esto al estado
            self.state.TW_Inserted = time_window


            #Guarda el request como un order para probar distintas inserciones con esa ventana de tiempo.
            self._assign_time_window(time_window)
            for insertion in self._enumerate_insertions():
                #Altera el routeplan interno del estado
                self._execute_insertion(insertion)
                #Recalcula los tiempos de llegada/salida de las paradas de la ruta.
                self._assign_visit_times()



                if self._is_assignment_feasible():  
                    self.state.Client_Accepted_TW = 1  
                    self.state.vehicle_inserted = insertion.route.id

                    immediate_cost, delay, travel_time = self._get_allocation_immediate_cost()
                    post_decision_future_cost = self._get_allocation_future_cost()
                    
                    #post_decision_future_cost_if_not_accepted = self._get_allocation_future_cost()

                    acceptance_state_cost = immediate_cost + post_decision_future_cost
                    Better_rejection_cost = 1

                    #Calculamos el costo de rechazo
                    #self.state.Client_Accepted_TW = 0
                    #costo_futuro_rechazo = self._get_allocation_future_cost() + rejection_state_cost - post_decision_future_cost - immediate_cost

                    if acceptance_state_cost < rejection_state_cost:
                        expected_cost = (1 - prob) * (rejection_state_cost) + (prob * acceptance_state_cost)
                        #expected_cost = (1 - prob) * (costo_futuro_rechazo) + (prob * acceptance_state_cost)
                        expected_marginal_cost = expected_cost - pre_decision_future_cost

                        #Guardamos el objeto action.
                        action = Action(
                            immediate_cost,
                            delay,
                            travel_time,
                            expected_marginal_cost,
                            time_window,
                            insertion,
                        )
                        actions.append(action)

                self._undo_insertion(insertion)
                self._deassign_visit_times()
            self._deassign_time_window()

        
        if len(actions) == 0:
            self.state.TW_Inserted = None
            self.state.Client_Accepted_TW = 0
            self.state.vehicle_inserted = None
            if No_vehicles == 0:
                self.number_of_unfeasible_actions_due_to_no_vehicles = 1
            elif Better_rejection_cost == 1:
                self.number_of_unfeasible_actions_due_to_large_cost = 1
            else:
                self.number_of_unfeasible_actions_due_to_other_reasons = 1

            return None, self.number_of_unfeasible_actions_due_to_no_vehicles, self.number_of_unfeasible_actions_due_to_large_cost, self.number_of_unfeasible_actions_due_to_other_reasons

        x = min(
            actions,
            key=lambda action: action.expected_cost  # closer TWs are preferred
        )

        self.state.Client_Accepted_TW = 1
        self.state.TW_Inserted = x.time_window
        self.state.vehicle_inserted = x.insertion.route.id

        return x, self.number_of_unfeasible_actions_due_to_no_vehicles, self.number_of_unfeasible_actions_due_to_large_cost, self.number_of_unfeasible_actions_due_to_other_reasons
