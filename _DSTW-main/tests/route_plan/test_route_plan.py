from lib.route_plan.route_plan import RoutePlan
from lib.entities.driver import Driver
from lib.elements.insertion import Insertion
from lib.route_plan.route_stop.pickup_stop import PickupStop
from lib.route_plan.route_stop.delivery_stop import DeliveryStop
from lib.route_plan.route import Route


class TestRoutePlan:
    def test_create_route_for_driver(
        self,
        route_plan: RoutePlan,
        driver1: Driver
    ):
        route_plan.create_route_for_driver(driver1)

        assert driver1.id in route_plan.routes


    def test_delete_route_for_driver(
        self,
        route_plan: RoutePlan,
        driver0: Driver
    ):
        route_plan.delete_route_for_driver(driver0)

        assert driver0.id not in route_plan.routes


    def test_insert(self, route_plan: RoutePlan, insertion: Insertion):
        route_plan.insert(insertion)

        assert len(insertion.route) == 2
        assert insertion.route[insertion.pickup_position].address == \
            insertion.order.store
        assert insertion.route[insertion.delivery_position].address == \
            insertion.order.home


    def test_extract(
        self,
        route_plan: RoutePlan,
        pickup_stop1: PickupStop,
        delivery_stop1: DeliveryStop,
        insertion: Insertion
    ):
        stops = [pickup_stop1, delivery_stop1]
        insertion.route.stops = stops
        route_plan.routes = {insertion.route.id: insertion.route}

        route_plan.extract(insertion)

        assert route_plan.routes[insertion.route.id].stops == []


    def test_step_route_for_driver(
        self,
        pickup_stop1: PickupStop,
        delivery_stop1: DeliveryStop,
        route_plan: RoutePlan,
        driver0: Driver
    ):
        pickup_stop1.departure_time = 1.6
        stops = [pickup_stop1, delivery_stop1]
        route = Route(driver0.id)
        route.stops = stops

        route_plan.routes = {
            driver0.id: route
        }

        next_stop = route_plan.step_route_for_driver(driver0)

        assert next_stop is pickup_stop1
        assert route_plan[driver0.id][0] is delivery_stop1
