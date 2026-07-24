from .stats_event import StatsEvent


class ResponseTimeEvent(StatsEvent):
    def __init__(self, time: float, response_time: float):
        self.time = time
        self.response_time = response_time
