from lib.elements.location import Location
from lib.elements.movement import Movement
from lib.entities.address import Address
from lib.entities.locatable import Locatable
from lib.entities.order import Order


class Driver(Locatable):
    """
    Cada conductor tiene un id unico, un tiempo en el que ingresa al sistema,
    tiempo en el que sale del sistema, y la ubicacion desde la que ingresa
    """

    def __init__(
        self, id: int, login_time: float, logout_time: float, login_address: Address
    ):
        self.id = id
        self.address = login_address
        self.readiness_time = login_time
        self.logout_time = logout_time

        self.loaded_orders = {}

    def execute_movement(self, movement: Movement):
        if self.logout_time < movement.arrival_time:
            raise Exception("Cannot exceed logout time")

        if self.address is not movement.origin:
            raise Exception("Incorrect origin")

        self.address = movement.destiny
        self.readiness_time = movement.arrival_time

    def execute_pickup(self, order: Order):
        if self.address is not order.store:
            raise Exception("Incorrect pickup address")

        if order.id in self.loaded_orders:
            raise Exception("Order already loaded")

        self.loaded_orders[order.id] = order

    def execute_delivery(self, order: Order):
        if self.address is not order.home:
            raise Exception("Incorrect delivery address")

        if order.id not in self.loaded_orders:
            raise Exception("Order not in loaded orders")

        del self.loaded_orders[order.id]

    @property
    def location(self) -> Location:
        return self.address.location

    def __repr__(self):
        return (
            f"Driver[{self.id}][{self.address}, {self.readiness_time:.2f}"
            f" -> {self.logout_time}]"
        )
