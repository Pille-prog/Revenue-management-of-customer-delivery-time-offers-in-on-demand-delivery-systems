import pytest
from lib.policies.visit_times_assigner.wait_until_next_time_window. \
    wait_until_next_time_window import WaitUntilNextTimeWindowVisitTimesAssigner
from lib.route_plan.route import Route
from lib.route_plan.route_stop.pickup_stop import PickupStop
from lib.route_plan.route_stop.delivery_stop import DeliveryStop
from lib.entities.order import Order
from lib.entities.store import Store
from lib.entities.home import Home
from lib.elements.location import Location
from lib.state.state import State
from lib.entities.driver import Driver
from lib.elements.time_window import TimeWindow


@pytest.fixture
def _route():
    location_store1 = Location(0.0, 0.0)
    store1 = Store(1, location_store1)

    location_home1 = Location(0.0, 1.0)
    home1 = Home(1, location_home1)

    time_window1 = TimeWindow(1.5, 2.5)
    order1 = Order(1, store1, home1, time_window1)

    location_store2 = Location(1.0, 1.0)
    store2 = Store(1, location_store2)

    location_home2 = Location(1.0, 0.0)
    home2 = Home(2, location_home2)

    time_window2 = TimeWindow(5.0, 6.0)
    order2 = Order(2, store2, home2, time_window2)

    pickup_stop1 = PickupStop(order1)
    delivery_stop1 = DeliveryStop(order1)
    pickup_stop2 = PickupStop(order2)
    delivery_stop2 = DeliveryStop(order2)

    stops = [pickup_stop1, delivery_stop1, pickup_stop2, delivery_stop2]
    route = Route(0)
    route.stops = stops

    return route


@pytest.fixture
def _driver():
    location_store0 = Location(-1.0, 0.0)
    store0 = Store(0, location_store0)

    return Driver(0, 0.0, 18.0, store0)


@pytest.fixture
def _state(_driver: Driver, _route: Route):
    _state = State.initial()
    _state.drivers[0] = _driver
    _state.route_plan.routes = {0: _route}

    return _state



class TestWaitUntilNextTimeWindowVisitTimesAssigner:
    @property
    def described_object(self) -> WaitUntilNextTimeWindowVisitTimesAssigner:
        try:
            return self._described_object
        except AttributeError:
            self._described_object = WaitUntilNextTimeWindowVisitTimesAssigner()
            return self._described_object


    def test_assign(self, mocker, _route: Route, _state: State):
        self.mock_travel_time(mocker)

        self.described_object.assign(_route, _state)

        assert _route.departure_time == 0.0

        assert _route[0].arrival_time == 1.0
        assert _route[0].departure_time == 1.0

        assert _route[1].arrival_time == 2.0
        assert _route[1].departure_time == 2.0

        assert _route[2].arrival_time == 3.0
        assert _route[2].departure_time == 4.0

        assert _route[3].arrival_time == 5.0
        assert _route[3].departure_time == float('inf')


    def mock_travel_time(self, mocker):
        path = ('lib.policies.visit_times_assigner'
                '.base.VisitTimesAssigner._get_travel_time')

        mocker.patch(path, return_value=1.0)
