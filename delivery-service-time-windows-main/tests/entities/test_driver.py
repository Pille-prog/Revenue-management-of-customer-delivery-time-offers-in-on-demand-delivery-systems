import pytest
from lib.elements.location import Location
from lib.entities.store import Store
from lib.entities.home import Home
from lib.entities.driver import Driver
from lib.elements.movement import Movement
from lib.entities.order import Order
from lib.elements.time_window import TimeWindow




class TestDriver:
    def test_execute_valid_movement(
        self,
        driver: Driver,
        movement: Movement
    ):
        driver.execute_movement(movement)

        assert driver.address is movement.destiny
        assert driver.readiness_time is movement.arrival_time


    def test_execute_wrong_origin_movement(
        self,
        driver: Driver,
        movement: Movement
    ):
        movement.origin, movement.destiny = movement.destiny, movement.origin

        with pytest.raises(Exception):
            driver.execute_movement(movement)


    def test_execute_wrong_arrival_time_movement(
        self,
        driver: Driver,
        movement: Movement
    ):
        movement.arrival_time = driver.logout_time + 0.1

        with pytest.raises(Exception):
            driver.execute_movement(movement)


    def test_execute_valid_pickup(
        self,
        driver: Driver,
        order: Order
    ):
        driver.execute_pickup(order)

        assert order.id in driver.loaded_orders


    def test_execute_wrong_store_pickup(
        self,
        driver: Driver,
        order: Order,
        store1: Store
    ):
        order.store = store1

        with pytest.raises(Exception):
            driver.execute_pickup(order)


    def test_execute_wrong_loaded_orders_pickup(
        self,
        driver: Driver,
        order: Order
    ):
        
        driver.loaded_orders[order.id] = order

        with pytest.raises(Exception):
            driver.execute_pickup(order)


    def test_execute_valid_delivery(
        self,
        driver: Driver,
        order: Order
    ):
        driver.address = order.home
        driver.loaded_orders[order.id] = order

        driver.execute_delivery(order)

        assert order.id not in driver.loaded_orders


    def test_execute_wrong_home_delivery(
        self,
        driver: Driver,
        order: Order,
        home1: Home
    ):
        order.home = home1

        with pytest.raises(Exception):
            driver.execute_delivery(order)


    def test_execute_wrong_loaded_orders_delivery(
        self,
        driver: Driver
    ):
        with pytest.raises(Exception):
            driver.execute_delivery(order)
