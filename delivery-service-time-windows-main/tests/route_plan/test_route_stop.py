import pytest
from lib.route_plan.route_stop.base import RouteStop
from lib.entities.order import Order


@pytest.fixture
def route_stop(order1: Order):
    return RouteStop(order1)


class TestRouteStop:
    def test_set_arrival_time(self, route_stop: RouteStop):
        arrival_time = 1.8

        route_stop.set_arrival_time(arrival_time)

        assert route_stop.arrival_time == 1.8


    def test_set_departure_time(self, route_stop: RouteStop):
        departure_time = 1.6

        route_stop.set_departure_time(departure_time)

        assert route_stop.departure_time == 1.6
