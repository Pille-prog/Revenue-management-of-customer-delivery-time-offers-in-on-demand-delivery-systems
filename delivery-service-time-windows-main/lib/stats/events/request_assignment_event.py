from .stats_event import StatsEvent


class RequestAssignmentEvent(StatsEvent):
    def __init__(self, time: float, request_id: int):
        self.time = time
        self.request_id = request_id
