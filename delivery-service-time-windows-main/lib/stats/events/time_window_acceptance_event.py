from .stats_event import StatsEvent


class TimeWindowAcceptanceEvent(StatsEvent):
    def __init__(self, time: float, request_id: int, is_assignment: bool):
        self.time = time
        self.request_id = request_id
        self.is_assignment = is_assignment
