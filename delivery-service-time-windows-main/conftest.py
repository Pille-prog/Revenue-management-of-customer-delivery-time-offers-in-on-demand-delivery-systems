import pytest
from lib.elements.location import Location
from lib.entities.store import Store
from lib.entities.home import Home
from lib.entities.driver import Driver
from lib.elements.movement import Movement
from lib.entities.order import Order
from lib.elements.time_window import TimeWindow
from lib.entities.request import Request
from lib.entities.customer import Customer
from typing import Dict
from lib.route_plan.route_plan import RoutePlan
from lib.route_plan.route import Route
from lib.state.state import State
from lib.elements.insertion import Insertion
from lib.route_plan.route_stop.pickup_stop import PickupStop
from lib.route_plan.route_stop.delivery_stop import DeliveryStop


@pytest.fixture
def driver(
    readiness_time: float,
    logout_time: float,
    store: Store
) -> Driver:
    return Driver(0, readiness_time, logout_time, store)


@pytest.fixture
def driver1(home: Home) -> Driver:
    return Driver(1, 1.2, 7.4, home)


@pytest.fixture
def readiness_time():
    return 0.5


@pytest.fixture
def logout_time():
    return 2.0


@pytest.fixture
def store():
    location = Location(1.0, 2.0)

    return Store(0, location)


@pytest.fixture
def store1():
    location = Location(0.0, 1.0)

    return Store(1, location)


@pytest.fixture
def home() -> Home:
    location = Location(2.0, 1.0)

    return Home(0, location)


@pytest.fixture
def home1() -> Home:
    location = Location(0.0, 2.0)

    return Home(1, location)


@pytest.fixture
def movement(
    store: Store,
    home: Home,
    readiness_time: float,
    logout_time: float
) -> Movement:
    return Movement(store, home, readiness_time + 0.1, logout_time - 0.1)


@pytest.fixture
def order(store: Store, home: Home):
    time_window = TimeWindow(1.0, 2.0)

    return Order(0, store, home, time_window)


@pytest.fixture
def order1(store1: Store, home1: Home):
    time_window = TimeWindow(3.0, 4.0)

    return Order(1, store1, home1, time_window)


@pytest.fixture
def customer() -> Customer:
    return Customer(0, [0.0, 1.0], 0.95)


@pytest.fixture
def _request(order1: Order, customer: Customer) -> Request:
    return Request(0, order1.store, order1.home, customer)


@pytest.fixture
def time_window() -> TimeWindow:
    return TimeWindow(0.0, 1.0)


@pytest.fixture
def time():
    return 1.0


@pytest.fixture
def orders(order: Order) -> Dict[int, Order]:
    return {order.id: order}


@pytest.fixture
def drivers(driver: Driver) -> Dict[int, Driver]:
    return {driver.id: driver}


@pytest.fixture
def route_plan(routes: Dict[int, Route]) -> RoutePlan:
    return RoutePlan(routes)


@pytest.fixture
def route() -> Route:
    return Route(0)


@pytest.fixture
def routes(route: Route) -> Dict[int, Route]:
    return {route.id: route}


@pytest.fixture
def state(
    time: float,
    orders: Dict[int, Order],
    drivers: Dict[int, Order],
    route_plan: RoutePlan,
    _request: Request
) -> State:
    return State(time, orders, drivers, route_plan, _request)


@pytest.fixture
def insertion(order1: Order, route: Route) -> Insertion:
    return Insertion(order1, route.id, 0, 1)


@pytest.fixture
def pickup_stop(order1: Order) -> PickupStop:
    return PickupStop(order1)


@pytest.fixture
def delivery_stop(order1: Order) -> DeliveryStop:
    return DeliveryStop(order1)


@pytest.fixture(autouse=True)
def reset(
    driver: Driver,
    pickup_stop: PickupStop,
    delivery_stop: DeliveryStop,
    readiness_time: float,
    store: Store,
    route: Route,
    route_plan: RoutePlan
):
    pickup_stop.__dict__.pop('arrival_time', None)
    pickup_stop.__dict__.pop('departure_time', None)

    delivery_stop.__dict__.pop('arrival_time', None)
    delivery_stop.__dict__.pop('departure_time', None)

    driver.readiness_time = readiness_time
    driver.address = store

    route.departure_time = float('inf')
    route.stops = []

    route_plan.routes = {route.id: route}
