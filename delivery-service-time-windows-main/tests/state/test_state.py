from lib.entities.driver import Driver
from lib.entities.order import Order
from lib.elements.time_window import TimeWindow
from lib.entities.request import Request
from lib.route_plan.route import Route
from lib.state.state import State
from lib.elements.insertion import Insertion


class TestState:
    def test_initial(self):
        initial_state = State.initial()

        assert initial_state.time == 0.0
        assert initial_state.orders == {}
        assert initial_state.drivers == {}
        assert len(initial_state.route_plan) == 0
        assert initial_state.request is None


    def test_set_time(self, state: State):
        state.set_time(2.0)

        assert state.time == 2.0


    def test_set_request(self, state: State, _request: Request):
        state.set_request(_request)

        assert state.request is _request


    def test_accept_request_with_time_window(
        self,
        state: State,
        time_window: TimeWindow, 
        _request: Request
    ):
        state.accept_request_with_time_window(time_window)

        assert _request.id in state.orders
        assert state.orders[_request.id].time_window is time_window
        assert state.request is None


    def test_remove_order(self, state: State, order: Order):
        state.remove_order(order)

        assert order.id not in state.orders


    def test_add_driver(self, state: State, driver: Driver):
        del state.route_plan.routes[driver.id]
        del state.drivers[driver.id]

        state.add_driver(driver)

        assert driver.id in state.drivers


    def test_remove_driver(self, state: State, driver: Driver):
        state.remove_driver(driver)

        assert driver.id not in state.drivers


    def test_set_departure_time_for_driver(self, state: State, driver: Driver):
        departure_time = 1.5

        state.set_departure_time_for_driver(driver, departure_time)

        assert state.route_plan[driver.id].departure_time == departure_time


    def test_get_route_for_driver(self, state: State, driver: Driver):
        route = state.get_route_for_driver(driver)

        assert route.id == driver.id


    def test_get_driver_for_route(self, state: State, route: Route):
        driver = state.get_driver_for_route(route)

        assert driver.id == route.id


    def test_route_is_in_movement_when_it_is_in_movement(
        self,
        state: State,
        driver: Driver, 
        route: Route
    ):
        driver.readiness_time = state.time + 0.1

        assert state.route_is_in_movement(route)


    def test_route_is_in_movement_when_it_is_not_in_movement(
        self,
        state: State,
        driver: Driver, 
        route: Route
    ):
        driver.readiness_time = state.time - 0.1

        assert not state.route_is_in_movement(route)


    def test_execute_insertion(self, state: State, insertion: Insertion):
        state.execute_insertion(insertion)

        route = state.route_plan[insertion.route_index]

        assert len(route) == 2
        assert route[0].address is insertion.order.store
        assert route[1].address is insertion.order.home
