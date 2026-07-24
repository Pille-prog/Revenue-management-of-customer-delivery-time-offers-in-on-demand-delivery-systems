from lib.state.state import State
from lib.elements.action import Action
from lib.policies.allocator.parameters import AllocatorParameters
from typing import Iterator, Tuple, Dict, List
from lib.elements.insertion import Insertion
from lib.route_plan.route import Route
from lib.route_plan.route_schedule import RouteSchedule
from lib.route_plan.route_stop.base import RouteStop
from lib.elements.time_window import TimeWindow
from lib.entities.driver import Driver
from lib.entities.request import Request
from lib.entities.home import Home
from lib.entities.store import Store

#Cambiamos _get_route_cost en donde este entrega route_cost, delay, travel time
# Cambiamos  _get_route_costs, donde le pasamos la posicion 0 del get route cost
# _get_allocation_immediate_cost le pasamos la posición 0 de get route cost
request_cutoff_time = 16.0
class Allocator:
    def __init__(self):
        self.number_of_unfeasible_actions_due_to_no_vehicles = 0
        self.number_of_unfeasible_actions_due_to_large_cost = 0
        self.number_of_unfeasible_actions_due_to_other_reasons = 0


    def get_action(self, state: State) -> Action:
        raise NotImplementedError


    def execute_action_on_state(self, action: Action, state: State):
        self._set_state(state)

        if action.insertion is None:
            return

        self._execute_insertion(action.insertion)
        self._assign_route_visit_times(action.insertion.route)


    def configurate(self, params: AllocatorParameters):
        self.future_cost_estimator = params.future_cost_estimator
        self.time_windows_generator = params.time_windows_generator
        self.visit_times_assigner = params.visit_times_assigner
        self.probability_of_acceptance_estimator = \
            params.probability_of_acceptance_estimator
        self.simulation_parameters = params.simulation_parameters

        self.future_cost_estimator.configurate(
            params.state_features_extractor
        )
        self.visit_times_assigner.configurate(
            params.simulation_parameters.travel_times_calculator
        )
        self.probability_of_acceptance_estimator.configurate(
            params.simulation_parameters.decision_model
        )


    def _set_state(self, state: State):
        self.state = state


    def _cache_route_schedules(self):
        self.route_schedules = self._get_route_schedules()


    def _get_route_schedules(self) -> Dict[int, RouteSchedule]:
        return {id: route.schedule for id, route in self.state.route_plan.items()}


    def _cache_route_costs(self):
        self.route_costs = self._get_route_costs()
        

    
    def _get_route_costs(self) -> Dict[int, float]:
        return {
            id: self._get_route_cost(route)[0]
            for id, route in self.state.route_plan.items()
        }


    def _get_route_cost(self, route: Route) -> Route:
        delay = sum([self._get_route_stop_delay_penalty(stop) for stop in route])
        travel_time = self._get_route_travel_time(route)
        #if hasattr(self, 'route') and route.id == self.route.id:
        #    print(route)
        #    print(f"[DEBUG] Travel time ruta {route.id}: {travel_time:.2f}")
        travel_time = 0
        route_cost = delay + travel_time
        #route_cost = delay 
        return route_cost, delay, travel_time


    def _get_leg_travel_time(self,prev_departure: float, curr_arrival: float) -> float:
        # Si alguno no está definido, no hay viaje:
        if prev_departure == float('inf') or curr_arrival == float('inf'):
            return 0.0
        # Siempre no negativo:
        if curr_arrival < prev_departure:
            print("ERROR, el travel time dió negativo entre dos posicion", curr_arrival - prev_departure)
        return max(0.0, curr_arrival - prev_departure)

    def _get_route_travel_time(self, route: Route) -> float:
        travel_time = 0.0

        # inicio de la ruta: salida del depósito
        last_dep = route.departure_time  
        for stop in route.stops:
            # leg = desde última salida hasta llegada a esta parada
            travel_time += self._get_leg_travel_time(last_dep, stop.arrival_time)
            # actualizamos para la siguiente iteración:
            last_dep = stop.departure_time
        
        
        #print("id de ruta", route.id, "Travel time acumulado calculado por mi", travel_time)
        return travel_time

    def _get_route_stop_delay_penalty(self, stop: RouteStop) -> float:
        if stop.type == "Pickup":
            return 0

        delay = self._get_delay_in_route_stop(stop)

        return self.simulation_parameters.penalizer.delay_penalty(delay)


    def _get_delay_in_route_stop(self, stop: RouteStop) -> float:
        return max(0, stop.arrival_time - stop.order.time_window.end)


    def _enumerate_insertions(self) -> Iterator[Insertion]:
        #Esto ocurre solo cuando hay requests. 
        order = self.state.orders[self.request.id]
        
        #Iteramos para cada objeto ruta en self.state.route_plan.
        for _, route in self.state.route_plan.items():
            for pickup_pos, delivery_pos in self._enumerate_route_positions(route):
                yield Insertion(route, order, pickup_pos, delivery_pos)


    def _enumerate_route_positions(self, route: Route) -> Tuple[int, int]:
        #Obtiene todas las posiciones posibles de pick up y delivery.
        #Hay que tener en cuenta que el pick up tiene que ser siosi antes que el delivery.
        for pickup_position in range(len(route) + 1):
            for delivery_position in range(pickup_position + 1, len(route) + 2):
                yield pickup_position, delivery_position


    def _execute_insertion(self, insertion: Insertion):
        #Guarda la acción de inserción en el estado.
        self.state.execute_insertion(insertion)
        self._cache_insertion_route(insertion)


    def _cache_insertion_route(self, insertion: Insertion):
        self.route = insertion.route


    def _generate_time_windows(self) -> List[TimeWindow]:
        return self.time_windows_generator.generate(self.state)


    def _assign_time_window(self, time_window: TimeWindow):
        self._cache_request(self.state.request)
        self.state.accept_request_with_time_window(time_window)


    def _cache_request(self, request: Request):
        self.request = request


    def _assign_visit_times(self):
        self._assign_route_visit_times(self.route)



    def _assign_route_visit_times(self, route: Route):
        self.visit_times_assigner.assign(route, self.state)


    def _is_assignment_feasible(self) -> bool:
        if self.simulation_parameters.driver_capacities != float('inf') and \
            not self._assignment_respects_driver_capacities():
            return False
        
        if not self._assignment_respects_work_schedule():
            return False
        
        # Hard time windows: revisa cada parada de todas las rutas
        if not self._respect_HardTW():
            return False
        
        #for driver_id, route in self.state.route_plan.items():
        #    for stop in route.stops:
               # imprime para depuración
                #print(f"Ruta {{route.id}} - Parada en {{stop.address}} llega a {{stop.arrival_time}}")
        #        if stop.arrival_time > stop.order.time_window.end or stop.arrival_time > request_cutoff_time:
                    #print(f"[ERROR] Violación TW en ruta {driver_id}, parada {stop.order.id}")
        #            return False


        return True
    


    def _assignment_respects_work_schedule(self) -> bool:
        driver = self._get_driver_for_route(self.route)

        if self.route.end_time > request_cutoff_time:
            #print("route end time", self.route.end_time, "request cutoff", request_cutoff_time)
            return False

        return self.route.end_time < driver.logout_time

    def _respect_HardTW(self):
        for stop in self.route.stops:
            if stop.arrival_time > stop.order.time_window.end or stop.arrival_time > request_cutoff_time:
                return False
        return True
    



    def _assignment_respects_driver_capacities(self) -> bool:
        driver = self._get_driver_for_route(self.route)

        num_loaded_orders = len(driver.loaded_orders)

        if self._delivery_is_pending(driver):
            num_loaded_orders -= 1
        elif self._pickup_is_pending(driver):
            num_loaded_orders += 1

        if num_loaded_orders > self.simulation_parameters.driver_capacities:
            return False

        for stop in self.route:
            if stop.is_pickup:
                num_loaded_orders += 1
            else:
                num_loaded_orders -= 1

            if num_loaded_orders > self.simulation_parameters.driver_capacities:
                return False

        return True


    def _pickup_is_pending(self, driver: Driver) -> bool:
        return self.state.time < driver.readiness_time and \
               isinstance(driver.address, Store)


    def _delivery_is_pending(self, driver: Driver) -> bool:
        return self.state.time < driver.readiness_time and \
               isinstance(driver.address, Home)


    def _get_driver_for_route(self, route: Route) -> Driver:
        return self.state.get_driver_for_route(route)


    def _get_allocation_immediate_cost(self) -> float:
        #Costo de la ruta luego de la inserción luego se resta con el costo anterior de la ruta.
        current_cost, delay, travel_time = self._get_route_cost(self.route)
        travel_time = 0
        immediate_cost = current_cost - self.route_costs[self.route.id]

        return immediate_cost, delay, travel_time


    def _get_allocation_future_cost(self) -> float:
        return self.future_cost_estimator.estimate_state_cost(self.state)


    def _get_insertion_route_schedule(self, insertion: Insertion) -> RouteSchedule:
        return insertion.route.schedule


    def _deassign_visit_times(self):
        self._deassign_route_visit_times(self.route)


    def _deassign_route_visit_times(self, route: Route):
        schedule = self._get_cached_route_schedule(route)
        self.visit_times_assigner.assign_from_schedule(route, schedule)


    def _get_cached_route_schedule(self, route: Route) -> RouteSchedule:
        return self.route_schedules[route.id]


    def _deassign_time_window(self):
        self.state.remove_order(self.state.orders[self.request.id])
        self.state.set_request(self.request)


    def _undo_insertion(self, insertion: Insertion):
        self.state.undo_insertion(insertion)
    