from lib.events.simulation.simulation_event import SimulationEvent
from lib.events.parameters import PICKUP
from lib.entities.driver import Driver
from lib.entities.order import Order


class PickupEvent(SimulationEvent):
    def __init__(self, time: float, driver: Driver, order: Order):
        self.time = time

        self.driver = driver
        self.order = order


    @property
    def code(self):
        return PICKUP


    def __repr__(self):
        return f"[PickupEvent] {self.driver} -> {self.order}"
