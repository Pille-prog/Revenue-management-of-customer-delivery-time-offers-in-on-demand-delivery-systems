from lib.route_plan.route_plan import RoutePlan
from lib.entities.driver import Driver
from lib.elements.insertion import Insertion
from lib.route_plan.route_stop.pickup_stop import PickupStop
from lib.route_plan.route_stop.delivery_stop import DeliveryStop
from lib.route_plan.route import Route


class TestRoutePlan:
    def test_create_route_for_driver(self, route_plan: RoutePlan, driver1: Driver):
        route_plan.create_route_for_driver(driver1)

        assert driver1.id in route_plan.routes


    def test_delete_route_for_driver(self, route_plan: RoutePlan, driver: Driver):
        route_plan.delete_route_for_driver(driver)

        assert driver.id not in route_plan.routes


    def test_insert(self, route_plan: RoutePlan, insertion: Insertion):
        route_plan.insert(insertion)

        route = route_plan.routes[insertion.route_index]

        assert len(route) == 2
        assert route[insertion.pickup_position].address == insertion.order.store
        assert route[insertion.delivery_position].address == insertion.order.home


    def test_extract(
        self,
        route_plan: RoutePlan,
        pickup_stop: PickupStop,
        delivery_stop: DeliveryStop,
        insertion: Insertion
    ):
        stops = [pickup_stop, delivery_stop]
        route = Route(insertion.route_index)
        route.stops = stops

        route_plan.routes = {
            insertion.route_index: route
        }

        route_plan.extract(insertion)

        assert route_plan.routes[insertion.route_index].stops == []


    def test_step_route_for_driver(
        self,
        pickup_stop: PickupStop,
        delivery_stop: DeliveryStop,
        route_plan: RoutePlan,
        driver: Driver
    ):
        pickup_stop.departure_time = 1.6
        stops = [pickup_stop, delivery_stop]
        route = Route(driver.id)
        route.stops = stops

        route_plan.routes = {
            driver.id: route
        }

        next_stop = route_plan.step_route_for_driver(driver)

        assert next_stop is pickup_stop
        assert route_plan[driver.id][0] is delivery_stop
