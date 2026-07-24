from lib.policies.reoptimizer.base import Reoptimizer
from lib.state.state import State
from lib.elements.insertion import Insertion
from lib.entities.order import Order
from lib.entities.driver import Driver
from lib.entities.home import Home
from lib.entities.store import Store
from lib.elements.action import Action
from lib.route_plan.route import Route
from lib.route_plan.route_schedule import RouteSchedule
from lib.route_plan.route_stop.base import RouteStop
from typing import Iterator, Tuple, List, Dict


REQUESTS_CUTOFF_TIME = 16.0


class UrgencyCheapestInsertionReoptimizer(Reoptimizer):
    def reoptimize(self, state: State):
        self._cache_cost(0.0)
        self._set_state(state)

        self._cache_route_schedules()
        self._cache_route_costs()

        #Se itera sobre los pedidos no asignados.
        for order in self._sorted_unassigned_orders():
            print("Entramos al reoptimzer")
            actions: List[Action] = []
            #Se obtiene el costo pre-decisión. Este costo es a partir del estado actual y la función de aproximación del modelo RLS.
            #Acá se tiene features que valoran el que no estén asignadas las órdenes.
            pre_decision_cost = self._get_allocation_future_cost()

            #Se obtiene el número de inserciones posibles para el pedido. dentro de todos los vehículos disponibles.
            #La ruta tiene la información tanto de cuando hacer un pickup y cuando hacer el delivery.
            for insertion in self._enumerate_insertions_for_order(order):
                #Cada inserción lleva asociada un pickup_stop y un delivery_stop, donde el pickup debe ir primero.
                self._execute_insertion(insertion)
                #Luego se invoca el objeto VisitTimesAssigner, el cual decide a que hora sale un vehículo para ir por el pickup. 
                #Calcula los tiempos de llegada a cada parada (stops) de la ruta.
                # la ruta es simplemente una lista ordenada de stops y el esquema de inserción decide en qué índices va cada pickup y cada delivery.
                self._assign_visit_times()

                if self._is_assignment_feasible():
                    immediate_cost = self._get_allocation_immediate_cost()
                    future_cost = self._get_allocation_future_cost()
                    post_decision_cost = immediate_cost + future_cost

                    action = Action(
                        immediate_cost,
                        post_decision_cost - pre_decision_cost,
                        None,
                        insertion
                    )
                    actions.append(action)

                self._undo_insertion(insertion)
                self._deassign_visit_times()

            if len(actions) == 0:
                continue

            chosen_action = self._choose_action(actions)

            if self._should_execute_action(chosen_action):
                self._execute_insertion(chosen_action.insertion)
                self._assign_visit_times()

                self._cache_cost(self.cached_cost + chosen_action.immediate_cost)
                self._recache_route_schedule()
                self._recache_route_cost()


    def _cache_route_schedules(self):
        self.route_schedules = self._get_route_schedules()


    def _get_route_schedules(self) -> Dict[int, RouteSchedule]:
        return {id: route.schedule for id, route in self.state.route_plan.items()}


    def _cache_route_costs(self):
        self.route_costs = self._get_route_costs()


    def _get_route_costs(self) -> Dict[int, float]:
        return {
            id: self._get_route_cost(route)
            for id, route in self.state.route_plan.items()
        }


    def _get_route_cost(self, route: Route) -> Route:
        return sum([self._get_route_stop_delay_penalty(stop) for stop in route])


    def _get_route_stop_delay_penalty(self, stop: RouteStop) -> float:
        if stop.type == "Pickup":
            return 0

        delay = self._get_delay_in_route_stop(stop)

        return self.penalizer.delay_penalty(delay)


    def _get_delay_in_route_stop(self, stop: RouteStop) -> float:
        return max(0, stop.arrival_time - stop.order.time_window.end)


    def _sorted_unassigned_orders(self) -> Iterator[Order]:
        #print("Pedidos no asignados", self.state.unassigned_orders.values())
        return sorted(
            self.state.unassigned_orders.values(),
            key=lambda order: order.time_window.end
        )


    def _enumerate_insertions_for_order(self, order: Order) -> Iterator[Insertion]:
        for _, route in self.state.route_plan.items():
            for pickup_pos, delivery_pos in self._enumerate_route_positions(route):
                #Se le da el objeto ruta, objeto order, el pickup position y delivery position.
                yield Insertion(route, order, pickup_pos, delivery_pos)


    def _enumerate_route_positions(self, route: Route) -> Tuple[int, int]:
        for pickup_position in range(len(route) + 1):
            for delivery_position in range(pickup_position + 1, len(route) + 2):
                yield pickup_position, delivery_position


    def _execute_insertion(self, insertion: Insertion):
        self.state.execute_insertion(insertion)
        self._cache_insertion_route(insertion)


    def _cache_insertion_route(self, insertion: Insertion):
        self.route = insertion.route


    def _assign_visit_times(self):
        self._assign_route_visit_times(self.route)


    def _assign_route_visit_times(self, route: Route):
        self.visit_times_assigner.assign(route, self.state)


    def _is_assignment_feasible(self) -> bool:
        if self.driver_capacities != float('inf') and not self._assignment_respects_driver_capacities():
            return False

        if not self._assignment_respects_work_schedule():
            return False

        return True


    def _assignment_respects_work_schedule(self) -> bool:
        driver = self._get_driver_for_route(self.route)

        return self.route.end_time < driver.logout_time


    def _assignment_respects_driver_capacities(self) -> bool:
        driver = self._get_driver_for_route(self.route)

        num_loaded_orders = len(driver.loaded_orders)

        if self._delivery_is_pending(driver):
            num_loaded_orders -= 1
        elif self._pickup_is_pending(driver):
            num_loaded_orders += 1

        if num_loaded_orders > self.driver_capacities:
            return False

        for stop in self.route:
            if stop.is_pickup:
                num_loaded_orders += 1
            else:
                num_loaded_orders -= 1

            if num_loaded_orders > self.driver_capacities:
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
        current_cost = self._get_route_cost(self.route)

        return current_cost - self.route_costs[self.route.id]


    def _get_allocation_future_cost(self) -> float:
        return self.future_cost_estimator.estimate_state_cost(self.state)


    def _get_insertion_route_schedule(self, insertion: Insertion) -> RouteSchedule:
        return insertion.route.schedule


    def _undo_insertion(self, insertion: Insertion):
        self.state.undo_insertion(insertion)


    def _deassign_visit_times(self):
        self._deassign_route_visit_times(self.route)


    def _deassign_route_visit_times(self, route: Route):
        schedule = self._get_cached_route_schedule(route)
        self.visit_times_assigner.assign_from_schedule(route, schedule)


    def _get_cached_route_schedule(self, route: Route) -> RouteSchedule:
        return self.route_schedules[route.id]


    def _should_execute_action(self, action: Action) -> bool:
        return (action.expected_cost < 0) or (self.state.time >= REQUESTS_CUTOFF_TIME)


    def _recache_route_schedule(self):
        self.route_schedules[self.route.id] = self.route.schedule


    def _recache_route_cost(self):
        self.route_costs[self.route.id] = self._get_route_cost(self.route)


    def _choose_action(self, actions: List[Action]) -> Action:
        return min(actions, key=lambda action: action.expected_cost)
