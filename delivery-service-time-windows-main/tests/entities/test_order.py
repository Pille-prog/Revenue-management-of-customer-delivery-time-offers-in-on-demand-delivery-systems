import pytest
from lib.elements.location import Location
from lib.entities.store import Store
from lib.entities.home import Home
from lib.entities.request import Request
from lib.entities.customer import Customer
from lib.elements.time_window import TimeWindow
from lib.entities.order import Order


class TestOrder:
    def test_from_request_and_time_window(
        self,
        _request: Request,
        time_window: TimeWindow
    ):
        order = Order.from_request_and_time_window(_request, time_window)

        assert order.id == _request.id
        assert order.store == _request.store
        assert order.home == _request.home
        assert order.time_window == time_window
