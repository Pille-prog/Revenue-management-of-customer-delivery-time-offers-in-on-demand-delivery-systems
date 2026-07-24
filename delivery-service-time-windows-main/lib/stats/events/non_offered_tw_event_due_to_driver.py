from .stats_event import StatsEvent


class NonOfferedTimeWindowEventDueToNoDrivers(StatsEvent):
    def __init__(
        self,
        time: float,
    ):
        self.time = time
