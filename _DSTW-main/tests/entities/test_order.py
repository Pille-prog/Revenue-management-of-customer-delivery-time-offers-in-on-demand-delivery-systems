from lib.entities.request import Request
from lib.elements.time_window import TimeWindow
from lib.entities.order import Order


class TestOrder:
    def test_from_request_and_time_window(self, request1: Request):
        time_window = TimeWindow(1.0, 2.0)
        order = Order.from_request_and_time_window(request1, time_window)

        assert order.id == request1.id
        assert order.store == request1.store
        assert order.home == request1.home
        assert order.time_window == time_window
