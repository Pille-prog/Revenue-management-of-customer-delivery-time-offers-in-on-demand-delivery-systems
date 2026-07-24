from lib.events.simulation.simulation_event import SimulationEvent
from lib.events.parameters import DELIVERY
from lib.entities.driver import Driver
from lib.entities.order import Order


class DeliveryEvent(SimulationEvent):
    def __init__(self, time: float, driver: Driver, order: Order):
        self.time = time

        self.driver = driver
        self.order = order


    @property
    def code(self):
        return DELIVERY


    def __repr__(self):
        return f"[DeliveryEvent] {self.driver} -> {self.order}"
