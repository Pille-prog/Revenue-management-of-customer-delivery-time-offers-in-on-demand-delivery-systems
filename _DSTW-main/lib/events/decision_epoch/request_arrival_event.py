from lib.events.decision_epoch.decision_epoch_event import DecisionEpochEvent
from lib.events.parameters import REQUEST_ARRIVAL
from lib.entities.request import Request


class RequestArrivalEvent(DecisionEpochEvent):
    def __init__(self, time: float, request: Request):
        self.time = time

        self.request = request


    @property
    def code(self):
        return REQUEST_ARRIVAL


    def __repr__(self):
        return f"[RequestArrivalEvent] {self.request}"
