from lib.entities.order import Order
from lib.entities.address import Address
from lib.entities.store import Store
from lib.elements.location import Location


class RouteStop:
    def __init__(self, order: Order):
        self.order = order


    def set_arrival_time(self, arrival_time: float):
        self.arrival_time = arrival_time


    def set_departure_time(self, departure_time: float):
        self.departure_time = departure_time


    @property
    def address(self) -> Address:
        raise NotImplementedError


    @property
    def location(self) -> Location:
        return self.address.location


    @property
    def is_pickup(self) -> bool:
        return isinstance(self.address, Store)


    @property
    def type(self):
        raise NotImplementedError


    def __repr__(self):
        try:
            return f"[{self.type}, {self.address}, [{self.arrival_time:.2f}, {self.departure_time:.2f}]]"
        except AttributeError:
            return f"[{self.type}, {self.address}]"

