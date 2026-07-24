from lib.entities.address import Address
from lib.elements.movement import Movement
from lib.entities.order import Order
from lib.elements.location import Location
from lib.entities.locatable import Locatable

class Driver(Locatable):
    def __init__(
        self,
        id: int,
        login_time: float,
        logout_time: float,
        login_address: Address
    ):
        self.id = id

        self.address = login_address

        self.readiness_time = login_time
        self.logout_time = logout_time

        self.login_time = login_time

        self.loaded_orders = {}


    def execute_movement(self, movement: Movement):
        if self.logout_time < movement.arrival_time:
            raise Exception("Cannot exceed logout time")

        if not self.address is movement.origin:
            raise Exception("Incorrect origin")

        #Me parece que cuando se ejecuta un movement el arrival_time considera el tiempo de servicio.
        self.address = movement.destiny
        self.readiness_time = movement.arrival_time


    def execute_pickup(self, order: Order):
        if not self.address is order.store:
            raise Exception("Incorrect pickup address")

        if order.id in self.loaded_orders:
            raise Exception("Order already loaded")

        self.loaded_orders[order.id] = order


    def execute_delivery(self, order: Order):
        if not self.address is order.home:
            raise Exception("Incorrect delivery address")

        if not order.id in self.loaded_orders:
            raise Exception("Order not in loaded orders")

        del self.loaded_orders[order.id]


    @property
    def location(self) -> Location:
        return self.address.location


    def __repr__(self):
        return (f"Driver[{self.id}][{self.address}, {self.readiness_time:.2f}"
                f" -> {self.logout_time}]")
