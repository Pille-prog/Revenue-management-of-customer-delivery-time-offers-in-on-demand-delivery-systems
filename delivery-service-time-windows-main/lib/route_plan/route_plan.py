from typing import Dict, ItemsView
from lib.route_plan.route import Route
from lib.route_plan.route_stop.base import RouteStop
from lib.entities.driver import Driver
from lib.elements.insertion import Insertion


class RoutePlan:
    def __init__(self, routes: Dict[int, Route] = {}):
        #Las rutas son un diccionario que posee como clave: id del conductor y entrega la ruta del conducto.
        self.routes = routes


    def create_route_for_driver(self, driver: Driver):
        if driver.id in self.routes:
            raise Exception("Driver already in route plan")

        self.routes[driver.id] = Route(driver.id)


    def delete_route_for_driver(self, driver: Driver):
        del self.routes[driver.id]


    def insert(self, insertion: Insertion):
        pickup_stop = insertion.route.build_pickup_stop(insertion.order)
        insertion.route.insert_stop(pickup_stop, insertion.pickup_position)

        delivery_stop = insertion.route.build_delivery_stop(insertion.order)
        insertion.route.insert_stop(delivery_stop, insertion.delivery_position)


    def extract(self, insertion: Insertion):
        insertion.route.remove_stop(insertion.delivery_position)
        insertion.route.remove_stop(insertion.pickup_position)


    def step_route_for_driver(self, driver: Driver) -> RouteStop:
        return self[driver.id].pop_next_stop()


    @property
    def earliest_departure_route(self) -> Route:
        if len(self.routes) == 0:
            return

        earliest_departure_route = min(
            self.routes.values(),
            key=lambda route: route.departure_time
        )

        if earliest_departure_route.departure_time == float('inf'):
            return

        return earliest_departure_route


    def __getitem__(self, index: int):
        return self.routes[index]


    def items(self) -> ItemsView[int, Route]:
        return self.routes.items()


    def __len__(self):
        return len(self.routes)


    def __repr__(self):
        s = "RoutePlan:"
        for route in self.routes.values():
            s += f"\n  - {route}"
        return s
