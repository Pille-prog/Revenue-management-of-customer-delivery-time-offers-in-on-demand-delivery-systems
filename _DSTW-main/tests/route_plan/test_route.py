from lib.route_plan.route import Route
from lib.entities.order import Order
from lib.route_plan.route_stop.pickup_stop import PickupStop
from lib.route_plan.route_stop.delivery_stop import DeliveryStop


class TestRoute:
    def test_build_pickup_stop(self, route0: Route, order0: Order):
        pickup_stop = route0.build_pickup_stop(order0)

        assert isinstance(pickup_stop, PickupStop)


    def test_build_delivery_stop(self, route0: Route, order0: Order):
        delivery_stop = route0.build_delivery_stop(order0)

        assert isinstance(delivery_stop, DeliveryStop)


    def test_insert_stop(
        self,
        pickup_stop1: PickupStop,
        delivery_stop1: DeliveryStop,
        route0: Route
    ):

        route0.insert_stop(pickup_stop1, 0)
        route0.insert_stop(delivery_stop1, 1)

        assert route0[0] is pickup_stop1
        assert route0[1] is delivery_stop1


    def test_remove_stop(
        self,
        pickup_stop1: PickupStop,
        delivery_stop1: DeliveryStop,
        route0: Route
    ):
        route0.stops = [pickup_stop1, delivery_stop1]

        route0.remove_stop(0)

        assert route0[0] is not pickup_stop1


    def test_pop_next_stop(
        self,
        pickup_stop1: PickupStop,
        delivery_stop1: DeliveryStop,
        route0: Route
    ):
        pickup_stop1.set_departure_time(1.5)
        route0.stops = [pickup_stop1, delivery_stop1]

        next_stop = route0.pop_next_stop()

        assert route0.stops[0] is delivery_stop1
        assert route0.departure_time == 1.5
        assert next_stop is pickup_stop1


    def test_schedule(
        self,
        route0: Route,
        pickup_stop1: PickupStop,
        delivery_stop1: DeliveryStop,
    ):
        pickup_stop1.set_arrival_time(1.0)
        pickup_stop1.set_departure_time(1.5)
        delivery_stop1.set_arrival_time(2.0)
        delivery_stop1.set_departure_time(float('inf'))

        route0.departure_time = 0.9
        route0.stops = [pickup_stop1, delivery_stop1]

        schedule = route0.schedule

        assert schedule.departure_time == 0.9
        assert schedule.stop_arrival_times == [1.0, 2.0]
        assert schedule.stop_departure_times == [1.5, float('inf')]
