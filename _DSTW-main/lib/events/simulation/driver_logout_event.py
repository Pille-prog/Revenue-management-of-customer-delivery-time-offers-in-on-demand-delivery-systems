from lib.events.simulation.simulation_event import SimulationEvent
from lib.events.parameters import DRIVER_LOGOUT
from lib.entities.driver import Driver


class DriverLogoutEvent(SimulationEvent):
    def __init__(self, time: float, driver: Driver):
        self.time = time

        self.driver = driver


    @property
    def code(self):
        return DRIVER_LOGOUT


    def __repr__(self):
        return f"[DriverLogoutEvent] {self.driver}"
