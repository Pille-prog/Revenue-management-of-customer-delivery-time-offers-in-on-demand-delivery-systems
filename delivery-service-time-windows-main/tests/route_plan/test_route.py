from lib.route_plan.route import Route
from lib.entities.order import Order
from lib.route_plan.route_stop.pickup_stop import PickupStop
from lib.route_plan.route_stop.delivery_stop import DeliveryStop


class TestRoute:
    def test_build_pickup_stop(self, route: Route, order: Order):
        pickup_stop = route.build_pickup_stop(order)

        assert isinstance(pickup_stop, PickupStop)


    def test_build_delivery_stop(self, route: Route, order: Order):
        delivery_stop = route.build_delivery_stop(order)

        assert isinstance(delivery_stop, DeliveryStop)


    def test_insert_stop(
        self,
        pickup_stop: PickupStop,
        delivery_stop: DeliveryStop,
        route: Route
    ):

        route.insert_stop(pickup_stop, 0)
        route.insert_stop(delivery_stop, 1)

        assert route[0] is pickup_stop
        assert route[1] is delivery_stop


    def test_remove_stop(
        self,
        pickup_stop: PickupStop,
        delivery_stop: DeliveryStop,
        route: Route
    ):
        route.stops = [pickup_stop, delivery_stop]

        route.remove_stop(0)

        assert route[0] is not pickup_stop


    def test_pop_next_stop(
        self,
        pickup_stop: PickupStop,
        delivery_stop: DeliveryStop,
        route: Route
    ):
        pickup_stop.set_departure_time(1.5)
        route.stops = [pickup_stop, delivery_stop]

        next_stop = route.pop_next_stop()

        assert route.stops[0] is delivery_stop
        assert route.departure_time == 1.5
        assert next_stop is pickup_stop


    def test_schedule(
        self,
        route: Route,
        pickup_stop: PickupStop,
        delivery_stop: DeliveryStop,
    ):
        pickup_stop.set_arrival_time(1.0)
        pickup_stop.set_departure_time(1.5)
        delivery_stop.set_arrival_time(2.0)
        delivery_stop.set_departure_time(float('inf'))

        route.departure_time = 0.9
        route.stops = [pickup_stop, delivery_stop]

        schedule = route.schedule

        assert schedule.departure_time == 0.9
        assert schedule.stop_arrival_times == [1.0, 2.0]
        assert schedule.stop_departure_times == [1.5, float('inf')]
