from .stats_event import StatsEvent


class NonOfferedTimeWindowEventDueOtherReasons(StatsEvent):
    def __init__(
        self,
        time: float,
    ):
        self.time = time
