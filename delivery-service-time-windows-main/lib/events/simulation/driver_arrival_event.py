from lib.events.simulation.simulation_event import SimulationEvent
from lib.events.parameters import DRIVER_ARRIVAL
from lib.entities.address import Address
from lib.entities.driver import Driver
from lib.entities.order import Order


class DriverArrivalEvent(SimulationEvent):
    def __init__(
        self,
        time: float,
        driver: Driver,
        address: Address,
        order: Order
    ):
        self.time = time

        self.driver = driver
        self.address = address
        self.order = order


    @property
    def code(self):
        return DRIVER_ARRIVAL


    def __repr__(self):
        return f"[DriverArrivalEvent] {self.driver}"
