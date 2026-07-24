from .stats_event import StatsEvent


class RequestArrivalEvent(StatsEvent):
    def __init__(self, time: float, request_id: int):
        self.time = time
        self.request_id = request_id
