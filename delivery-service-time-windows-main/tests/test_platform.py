from lib.platform.platform import Platform
from lib.state.state import State
from lib.entities.driver import Driver
from lib.entities.store import Store
from lib.entities.home import Home
from lib.entities.order import Order
from lib.entities.address import Address
from lib.elements.time_window import TimeWindow
from lib.elements.location import Location
from lib.entities.customer import Customer
from lib.route_plan.route_plan import RoutePlan
from lib.route_plan.route import Route
from lib.route_plan.route_stop.pickup_stop import PickupStop
from lib.route_plan.route_stop.delivery_stop import DeliveryStop
from lib.entities.request import Request
from lib.events.decision_epoch.request_arrival_event import RequestArrivalEvent
from lib.events.decision_epoch.driver_login_event import DriverLoginEvent
from lib.events.simulation.driver_logout_event import DriverLogoutEvent
from lib.events.simulation.driver_departure_event import DriverDepartureEvent
from lib.events.simulation.driver_arrival_event import DriverArrivalEvent
from lib.events.simulation.pickup_event import PickupEvent
from lib.events.simulation.delivery_event import DeliveryEvent
from unittest.mock import Mock
from sortedcontainers import SortedList
from lib.events.parameters import (
    REQUEST_ARRIVAL, DRIVER_LOGIN, DRIVER_LOGOUT,
    DRIVER_DEPARTURE, DRIVER_ARRIVAL, PICKUP, DELIVERY)


class TestPlatform:
    def test_load_realization(self):
        platform = Platform()
        path = "tests/data/test_realization.txt"

        platform.load_realization(path)

        assert len(platform.stores) == 2
        assert platform.stores[0].id == 0
        assert platform.stores[1].location == [-2.36, -0.68]

        assert len(platform.homes) == 2
        assert platform.homes[0].id == 0
        assert platform.homes[1].location == [0.93, 0.12]

        assert len(platform.customers) == 2
        assert platform.customers[0].id == 0
        assert platform.customers[0].betas == [0.00, 1.24]
        assert platform.customers[1].probability_of_acceptance == 0.12

        assert len(platform.events) == 8

        assert platform.events[7].time == 0.37
        assert platform.events[7].driver.address.id == 0

        assert platform.events[1].time == 3.18
        assert platform.events[1].driver.logout_time == 3.18

        assert platform.events[0].time == 3.89
        assert platform.events[0].request.store.id == 0
        assert platform.events[0].request.home.id == 1
        assert platform.events[0].request.customer.id == 1


    def test_handle_request_arrival_event(self):
        state = self._build_state()
        event = self._build_request_arrival_event()

        platform = Platform()
        platform.state = state
        platform.cost = 0.0

        params_mock = Mock()
        policy_mock = Mock()

        policy_mock.reoptimize = Mock()
        policy_mock.offer_time_window = Mock(return_value=TimeWindow(4.0, 5.0))

        customer_decision_model_mock = Mock()
        customer_decision_model_mock.utility.return_value = 1.0

        decision_model_mock = Mock()
        decision_model_mock.for_customer.return_value = customer_decision_model_mock

        penalizer_mock = Mock()
        penalizer_mock.rejection_penalty.return_value = 3.0

        params_mock.decision_model = decision_model_mock
        params_mock.penalizer = penalizer_mock

        platform.policy = policy_mock
        platform.params = params_mock

        def allocate_order_side_effect(*args):
            tw = TimeWindow(4.0, 5.0)
            order = Order.from_request_and_time_window(event.request, tw)

            pickup_stop = PickupStop(order)
            delivery_stop = DeliveryStop(order)

            route = platform.state.route_plan.routes[0]

            route.stops.append(pickup_stop)
            route.stops.append(delivery_stop)

            route.departure_time = 2.0
            route.stops[0].arrival_time = 3.0
            route.stops[0].departure_time = 3.0
            route.stops[1].arrival_time = 4.0
            route.stops[1].departure_time = 4.0
            route.stops[2].arrival_time = 5.0
            route.stops[2].departure_time = float('inf')

            return 5.0

        policy_mock.allocate_order.side_effect = allocate_order_side_effect

        platform._handle_event(event)

        assert policy_mock.reoptimize.called
        assert policy_mock.offer_time_window.called
        assert policy_mock.allocate_order.called
        assert len(platform.state.orders) == 2
        assert platform.state.route_plan.routes[0].departure_time == 2.0
        assert platform.state.route_plan.routes[0].stops[0].departure_time == 3.0
        assert platform.state.route_plan.routes[0].stops[2].arrival_time == 5.0
        assert platform.state.request is None
        assert platform.state.orders[1].time_window == [4.0, 5.0]


    def _build_state(self) -> State:
        time = 1.5

        store0_location = Location(0.0, 0.0)
        store0 = Store(0, store0_location)

        home0_location = Location(1.0, 0.0)
        home0 = Home(0, home0_location)

        time_window0 = TimeWindow(3.0, 4.0)

        order0 = Order(0, store0, home0, time_window0)

        driver0 = Driver(0, 0.0, 6.0, store0)
        driver0.loaded_orders = {0: order0}

        delivery_stop = DeliveryStop(order0)
        delivery_stop.arrival_time = 3.0
        delivery_stop.departure_time = float('inf')

        route = Route(0)
        route.stops = [delivery_stop]
        route.departure_time = 2.0

        route_plan = RoutePlan({0: route})

        return State(time, {0: order0}, {0: driver0}, route_plan, None)


    def _build_request_arrival_event(self) -> RequestArrivalEvent:
        time = 1.5

        store1_location = Location(1.0, 1.0)
        store1 = Store(1, store1_location)

        home1_location = Location(0.0, 1.0)
        home1 = Home(1, home1_location)

        betas1 = [0.0, 1.0]
        probability_of_acceptance1 = 0.85
        customer1 = Customer(1, betas1, probability_of_acceptance1)

        request = Request(1, store1, home1, customer1)

        return RequestArrivalEvent(time, request)


    def test_handle_driver_login_event(self):
        state = self._build_state()
        event = self._build_driver_login_event()

        platform = Platform()
        platform.state = state

        policy_mock = Mock()
        policy_mock.reoptimize = Mock()

        platform.policy = policy_mock

        platform._handle_event(event)

        assert len(platform.state.drivers) == 2
        assert platform.state.drivers[1].logout_time == 4.5
        assert platform.state.drivers[1].readiness_time == 1.5


    def _build_driver_login_event(self) -> DriverLoginEvent:
        time = 1.5

        store1_location = Location(1.0, 1.0)
        store1 = Store(1, store1_location)

        driver1 = Driver(1, time, 4.5, store1)

        return DriverLoginEvent(time, driver1)


    def test_handle_driver_logout_event(self):
        state = self._build_state()

        store1_location = Location(1.0, 1.0)
        store1 = Store(1, store1_location)

        driver1 = Driver(1, 0.5, 1.5, store1)

        state.drivers[1] = driver1
        state.route_plan.routes[1] = Route(1)

        event = self._build_driver_logout_event(driver1)

        platform = Platform()
        platform.state = state

        platform._handle_event(event)

        assert len(platform.state.drivers) == 1
        assert driver1.id not in platform.state.drivers


    def _build_driver_logout_event(self, driver: Driver) -> DriverLogoutEvent:
        return DriverLogoutEvent(driver.logout_time, driver)


    def test_handle_driver_departure_event(self):
        store0_location = Location(0.0, 0.0)
        store0 = Store(0, store0_location)

        store1_location = Location(1.0, 0.0)
        store1 = Store(1, store1_location)

        home1_location = Location(1.0, 1.0)
        home1 = Home(1, home1_location)

        time_window = TimeWindow(0.0, 10.0)

        order1 = Order(1, store1, home1, time_window)

        driver1 = Driver(1, 0.5, 3.5, store0)

        event = self._build_driver_departure_event(driver1, store1)

        stop = PickupStop(order1)
        stop.departure_time = float('inf')
        route = Route(1, [stop], None)

        state = State(1.5, {}, {1: driver1}, RoutePlan({1: route}))

        platform = Platform()

        platform.state = state
        platform.events = SortedList(key=lambda event: -event.time)

        platform._calculate_travel_time = Mock(return_value=1.0)

        platform._handle_event(event)

        assert driver1.address is store1
        assert driver1.readiness_time == 2.5
        assert len(platform.events) == 1
        assert isinstance(platform.events[0], DriverArrivalEvent)


    def _build_driver_departure_event(
        self,
        driver: Driver,
        address: Address
    ) -> DriverDepartureEvent:
        return DriverDepartureEvent(1.5, driver, address)


    def test_handle_driver_arrival_event(self):
        state = self._build_state()

        driver = state.drivers[0]
        address = state.orders[0].home

        event = self._build_driver_arrival_event(driver, address)

        platform = Platform()
        platform.state = state
        platform.events = SortedList(key=lambda event: -event.time)

        platform._handle_event(event)

        assert len(platform.events) == 1
        assert isinstance(platform.events[0], DeliveryEvent)


    def _build_driver_arrival_event(
        self,
        driver: Driver,
        address: Address
    ) -> DriverArrivalEvent:
        return DriverArrivalEvent(None, driver, address, None)


    def test_handle_pickup_event(self):
        store = Store(0, None)
        driver = Driver(None, None, None, store)
        order = Order(0, store, None, None)

        event = self._build_pickup_event(driver, order)

        platform = Platform()

        platform._handle_event(event)

        assert len(driver.loaded_orders) == 1
        assert driver.loaded_orders[0] == order


    def _build_pickup_event(self, driver: Driver, order: Order) -> PickupEvent:
        return PickupEvent(None, driver, order)


    def test_handle_delivery_event(self):
        home = Home(0, None)
        order = Order(0, None, home, None)

        driver = Driver(None, None, None, home)
        driver.loaded_orders = {0: order}

        state = State.initial()
        state.orders = {0: order}

        platform = Platform()
        platform.state = state

        event = self._build_delivery_event(driver, order)

        platform._handle_event(event)

        assert len(driver.loaded_orders) == 0
        assert order.id not in state.orders


    def _build_delivery_event(self, driver: Driver, order: Order) -> DeliveryEvent:
        return DeliveryEvent(None, driver, order)


    def test_simulate(self):
        store0 = Store(0, Location(0.0, 0.0))
        store1 = Store(1, Location(1.0, 1.0))

        home0 = Home(0, Location(1.0, 0.0))
        home1 = Home(1, Location(0.0, 1.0))
        home2 = Home(2, Location(10.0, 10.0))

        customer0 = Customer(0, [1.0, -1.0], 1.0)
        customer1 = Customer(1, [2.0, -2.0], 1.0)
        customer2 = Customer(2, [3.0, -3.0], 0.0)

        request0 = Request(0, store0, home0, customer0)
        request1 = Request(1, store1, home1, customer1)
        request2 = Request(2, store0, home2, customer2)

        driver0 = Driver(0, 0.5, 3.6, store1)
        driver1 = Driver(1, 1.5, 5.5, store0)

        PRIORITIES = {
            DRIVER_ARRIVAL: 6, 
            DELIVERY: 5,
            PICKUP: 4, 
            DRIVER_DEPARTURE: 3,
            DRIVER_LOGOUT: 2,
            REQUEST_ARRIVAL: 1,
            DRIVER_LOGIN: 0,
        }

        events = SortedList(
            [
                RequestArrivalEvent(1.0, request0),
                RequestArrivalEvent(2.0, request1),
                RequestArrivalEvent(3.0, request2),
                DriverLoginEvent(0.5, driver0),
                DriverLogoutEvent(3.6, driver0),
                DriverLoginEvent(1.5, driver1),
                DriverLogoutEvent(5.5, driver1)
            ],
            key=lambda event: [-event.time, PRIORITIES[event.code]]
        )

        # Driver0 -> 0.5 login -> 1.0 viaja de store1 -> 2.41 llega a store0 -> 2.5 viaja a home0 -> 3.5 llega a home0 -> 3.6 se desconecta
        # Driver1 -> 1.5 login -> 2.0 viaja de store0 -> 3.41 llega a store1 -> 3.41 viaja a home1 -> 4.41 llega a home0 -> 5.5 se desconecta
        # Request0 -> ofrecer ventana [2.5, 3.5] -> acepta
        # Request1 -> ofrecer ventana [3.0, 4.0] -> acepta
        # Request2 -> ofrecer ventana [5.0, 6.0] -> rechaza

        platform = Platform()

        params_mock = Mock()
        penalizer_mock = Mock()
        penalizer_mock.rejection_penalty.return_value = 3.0
        params_mock.penalizer = penalizer_mock

        customer_decision_model_mock = Mock()
        customer_decision_model_mock.utility.return_value = 0.5
        decision_model_mock = Mock()
        decision_model_mock.for_customer.return_value = customer_decision_model_mock
        params_mock.decision_model = decision_model_mock

        def euclidean_distance(loc1, loc2):
            diff = loc1 - loc2
            module = (diff.x ** 2 + diff.y ** 2) ** 0.5

            return round(module, 2)

        travel_times_calculator_mock = Mock()
        travel_times_calculator_mock.calculate = Mock(side_effect=euclidean_distance)
        params_mock.travel_times_calculator = travel_times_calculator_mock

        policy_mock = Mock()
        policy_mock.reoptimize = Mock(return_value=None)
        policy_mock.offer_time_window = Mock(
            side_effect=[
                TimeWindow(3.5, 4.5),
                TimeWindow(3.0, 4.0),
                TimeWindow(5.0, 6.0)
            ]
        )
        policy_mock.allocate_order = Mock(
            side_effect=[0, 0]
        )

        def first_side_effect():
            order = Order(0, request0.store, request0.home, TimeWindow(2.5, 3.5))

            pickup_stop = PickupStop(order)
            delivery_stop = DeliveryStop(order)

            route = platform.state.route_plan[0]

            route.stops.append(pickup_stop)
            route.stops.append(delivery_stop)

            route.departure_time = 1.0
            route.stops[0].arrival_time = 2.41
            route.stops[0].departure_time = 2.5
            route.stops[1].arrival_time = 3.5
            route.stops[1].departure_time = float('inf')

            return 0.0


        def second_side_effect():
            order = Order(1, request1.store, request1.home, TimeWindow(3.0, 4.0))

            pickup_stop = PickupStop(order)
            delivery_stop = DeliveryStop(order)

            route = platform.state.route_plan[1]

            route.stops.append(pickup_stop)
            route.stops.append(delivery_stop)

            route.departure_time = 2.0
            route.stops[0].arrival_time = 3.41
            route.stops[0].departure_time = 3.41
            route.stops[1].arrival_time = 4.41
            route.stops[1].departure_time = float('inf')

            return 0.41


        allocate_order_side_effect_functions = [first_side_effect, second_side_effect]
        def allocate_order_side_effect(*args):
            return allocate_order_side_effect_functions.pop(0)()

        policy_mock.allocate_order = Mock(side_effect=allocate_order_side_effect)

        platform.events = events
        platform.simulate(params_mock, policy_mock)

        assert platform.cost == 3.41
