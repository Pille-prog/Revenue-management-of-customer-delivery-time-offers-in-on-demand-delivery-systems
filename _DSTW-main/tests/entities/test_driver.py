import pytest
from lib.entities.store import Store
from lib.entities.home import Home
from lib.entities.driver import Driver
from lib.elements.movement import Movement
from lib.entities.order import Order


class TestDriver:
    def test_execute_valid_movement(
        self,
        driver0: Driver,
        home0: Home
    ):
        movement = Movement(
            origin = driver0.address,
            destiny = home0,
            departure_time = driver0.readiness_time + 0.1,
            arrival_time = driver0.logout_time - 0.1
        )

        driver0.execute_movement(movement)

        assert driver0.address is movement.destiny
        assert driver0.readiness_time is movement.arrival_time


    def test_execute_wrong_origin_movement(
        self,
        driver0: Driver,
        home0: Home,
        store0: Store
    ):
        movement = Movement(
            origin = home0,
            destiny = store0,
            departure_time = driver0.readiness_time + 0.1,
            arrival_time = driver0.logout_time - 0.1
        )

        with pytest.raises(Exception):
            driver0.execute_movement(movement)


    def test_execute_wrong_arrival_time_movement(
        self,
        driver0: Driver,
        home0: Home
    ):
        movement = Movement(
            origin = driver0.address,
            destiny = home0,
            departure_time = driver0.readiness_time + 0.1,
            arrival_time = driver0.logout_time + 0.1
        )

        with pytest.raises(Exception):
            driver0.execute_movement(movement)


    def test_execute_valid_pickup(self, driver0: Driver, order0: Order):
        driver0.execute_pickup(order0)

        assert order0.id in driver0.loaded_orders


    def test_execute_wrong_store_pickup(self, driver0: Driver, store1: Store):
        order = Order(None, store1, None, None)

        with pytest.raises(Exception):
            driver0.execute_pickup(order)


    def test_execute_wrong_loaded_orders_pickup(
        self,
        driver0: Driver,
        order0: Order
    ):

        driver0.loaded_orders[order0.id] = order0

        with pytest.raises(Exception):
            driver0.execute_pickup(order0)


    def test_execute_valid_delivery(self, driver0: Driver, order0: Order):
        driver0.address = order0.home
        driver0.loaded_orders[order0.id] = order0

        driver0.execute_delivery(order0)

        assert order0.id not in driver0.loaded_orders


    def test_execute_wrong_home_delivery(self, driver0: Driver, order0: Order):
        driver0.loaded_orders[order0.id] = order0

        with pytest.raises(Exception):
            driver0.execute_delivery(order0)


    def test_execute_wrong_loaded_orders_delivery(
        self,
        driver0: Driver,
        order0: Order
    ):
        driver0.address = order0.home

        with pytest.raises(Exception):
            driver0.execute_delivery(order0)
