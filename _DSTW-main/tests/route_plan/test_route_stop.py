import pytest
from lib.route_plan.route_stop.base import RouteStop
from lib.entities.order import Order


@pytest.fixture
def route_stop(order1: Order):
    return RouteStop(order1)


class TestRouteStop:
    def test_set_arrival_time(self, pickup_stop1: RouteStop):
        arrival_time = 1.8

        pickup_stop1.set_arrival_time(arrival_time)

        assert pickup_stop1.arrival_time == 1.8


    def test_set_departure_time(self, delivery_stop1: RouteStop):
        departure_time = 1.6

        delivery_stop1.set_departure_time(departure_time)

        assert delivery_stop1.departure_time == 1.6
