import pytest
from typing import Dict
from lib.entities.store import Store
from lib.entities.driver import Driver
from lib.elements.location import Location
from lib.entities.request import Request
from lib.entities.order import Order
from lib.entities.home import Home
from lib.elements.time_window import TimeWindow
from lib.entities.customer import Customer
from lib.route_plan.route_stop.pickup_stop import PickupStop
from lib.route_plan.route_stop.delivery_stop import DeliveryStop
from lib.route_plan.route import Route
from lib.route_plan.route_plan import RoutePlan
from lib.elements.insertion import Insertion
from lib.state.state import State


@pytest.fixture
def store0() -> Store:
    return Store(
        id = 0,
        location = Location(1.0, 2.0)
    )


@pytest.fixture
def store1() -> Store:
    return Store(
        id = 1,
        location = Location(0.0, 1.0)
    )


@pytest.fixture
def home0()-> Home:
    return Home(
        id = 0,
        location = Location(2.0, 1.0)
    )


@pytest.fixture
def home1()-> Home:
    return Home(
        id = 1,
        location = Location(0.0, 2.0)
    )


@pytest.fixture
def driver0(store0: Store) -> Driver:
    return Driver(
        id = 0,
        login_time = 0.5,
        logout_time = 2.0,
        login_address = store0
    )


@pytest.fixture
def driver1(home0: Home) -> Driver:
    return Driver(
        id = 1,
        login_time = 1.2,
        logout_time = 7.4,
        login_address = home0
    )


@pytest.fixture
def customer1() -> Customer:
    return Customer(
        id = 1,
        betas = [3.5, -1.35],
        probability_of_acceptance = 0.95
    )


@pytest.fixture
def request1(store1: Store, home1: Home, customer1: Customer) -> Request:
    return Request(
        id = 1,
        store = store1,
        home = home1,
        customer = customer1
    )


@pytest.fixture
def order0(store0: Store, home0: Home) -> Order:
    return Order(
        id = 0,
        store = store0,
        home = home0,
        time_window = TimeWindow(1.0, 2.0)
    )


@pytest.fixture
def order1(request1: Request) -> Order:
    return Order(
        id = 1,
        store = request1.store,
        home = request1.home,
        time_window = TimeWindow(1.0, 2.0)
    )


@pytest.fixture
def pickup_stop1(order1: Order) -> PickupStop:
    return PickupStop(
        order = order1
    )


@pytest.fixture
def delivery_stop1(order1: Order) -> DeliveryStop:
    return DeliveryStop(
        order = order1
    )


@pytest.fixture
def route0() -> Route:
    return Route(
        id = 0
    )


@pytest.fixture
def route_plan(route0: Route) -> RoutePlan:
    return RoutePlan(
        routes = {0: route0}
    )


@pytest.fixture
def insertion(order0: Order, route0: Route):
    return Insertion(
        route = route0,
        order = order0,
        pickup_position = 0,
        delivery_position = 1
    )


@pytest.fixture
def state(
    order0: Order,
    driver0: Driver,
    route_plan: RoutePlan,
    request1: Request
) -> State:
    return State(
        accumulated_cost = 3.0,
        time = 1.0,
        orders = {0: order0},
        drivers = {0: driver0},
        route_plan = route_plan,
        request = request1
    )


@pytest.fixture(autouse=True)
def reset(
    driver0: Driver,
    store0: Store,
    pickup_stop1: PickupStop,
    delivery_stop1: DeliveryStop,
    route0: Route,
    route_plan: RoutePlan,
    state: State,
    order0: Order
):
    driver0.readiness_time = 0.5
    driver0.address = store0
    driver0.loaded_orders = {}

    pickup_stop1.__dict__.pop('arrival_time', None)
    pickup_stop1.__dict__.pop('departure_time', None)

    delivery_stop1.__dict__.pop('arrival_time', None)
    delivery_stop1.__dict__.pop('departure_time', None)

    order0.assigned_route = None

    route0.departure_time = float('inf')
    route0.stops = []

    route_plan.routes = {0: route0}

    state.accumulated_cost = 3.0
    state.time = 1.0
    state.orders = {0: order0}
    state.drivers = {0: driver0}
