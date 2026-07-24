from lib.state.state import State
from lib.entities.locatable import Locatable
from lib.route_plan.route_schedule import RouteSchedule
from lib.route_plan.route import Route
from lib.simulation.travel_times_calculator.base import TravelTimesCalculator


class VisitTimesAssigner:
    def assign(self, route: Route, state: State):
        #Se asigna el tiempo de salida al objeto ruta. Considerando completar lo que ya estaba haciendo el vehículo
        self.assign_departure_time(route, state)
        #Se obtiene el tiempo de llegada a la primera parada (objeto RouteStop) considerando el tiempo de servicio.
        self.assign_first_arrival_time(route, state)
        #Asigna a cada objeto parada (RouteStop) el tiempo de llegada a esa posición y el tiempo de salida de la posición.
        self.assign_visit_times(route, state)


    def assign_from_schedule(self, route: Route, schedule: RouteSchedule):
        route.set_schedule(schedule)


    def assign_departure_time(self, route: Route, state: State):
        raise NotImplementedError


    def assign_first_arrival_time(self, route: Route, state: State):
        raise NotImplementedError


    def assign_visit_times(self, route: Route, state: State):
        raise NotImplementedError


    def configurate(self, travel_times_calculator: TravelTimesCalculator):
        self.travel_times_calculator = travel_times_calculator


    def _get_travel_time(self, origin: Locatable, destiny: Locatable) -> float:
        return self.travel_times_calculator.calculate(
            origin.location,
            destiny.location
        )
