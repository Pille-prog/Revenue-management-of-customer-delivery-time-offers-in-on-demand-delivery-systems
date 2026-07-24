from lib.events.simulation.simulation_event import SimulationEvent
from lib.events.parameters import DRIVER_DEPARTURE
from lib.entities.driver import Driver
from lib.entities.address import Address


class DriverDepartureEvent(SimulationEvent):
    def __init__(self, time: float, driver: Driver, address: Address):
        self.time = time

        self.driver = driver
        self.address = address


    @property
    def code(self):
        return DRIVER_DEPARTURE


    def __repr__(self):
        return f"[DriverDepartureEvent] {self.driver} -> {self.address}"
