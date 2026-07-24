from lib.route_plan.route_schedule import RouteSchedule
from lib.route_plan.route import Route
from lib.route_plan.route_stop.pickup_stop import PickupStop
from lib.route_plan.route_stop.delivery_stop import DeliveryStop
from lib.entities.order import Order


class TestRouteSchedule:
    def test_from_route(
        self,
        pickup_stop: PickupStop,
        delivery_stop: DeliveryStop,
        route: Route
    ):
        pickup_stop.set_arrival_time(1.0)
        pickup_stop.set_departure_time(1.5)
        delivery_stop.set_arrival_time(2.0)
        delivery_stop.set_departure_time(float('inf'))

        route.departure_time = 0.9
        route.stops = [pickup_stop, delivery_stop]

        schedule = RouteSchedule.from_route(route)

        assert schedule.departure_time == 0.9
        assert schedule.stop_arrival_times == [1.0, 2.0]
        assert schedule.stop_departure_times == [1.5, float('inf')]
