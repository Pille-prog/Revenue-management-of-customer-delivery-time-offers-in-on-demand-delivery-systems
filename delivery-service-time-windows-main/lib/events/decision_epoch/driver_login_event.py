from lib.events.decision_epoch.decision_epoch_event import DecisionEpochEvent
from lib.events.parameters import DRIVER_LOGIN
from lib.entities.driver import Driver


class DriverLoginEvent(DecisionEpochEvent):
    def __init__(self, time: float, driver: Driver):
        self.time = time

        self.driver = driver


    @property
    def code(self):
        return DRIVER_LOGIN


    def __repr__(self):
        return f"[DriverLoginEvent] {self.driver}"
