from .stats_event import StatsEvent


class TimeWindowOfferEvent(StatsEvent):
    def __init__(
        self,
        time: float,
        request_id: int,
        hours: float,
        response_time: float
    ):
        self.time = time
        self.request_id = request_id
        self.hours = hours
        self.response_time = response_time
