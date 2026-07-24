from .stats_event import StatsEvent


class NoneOfferedDueToLargeCost(StatsEvent):
    def __init__(
        self,
        time: float,
    ):
        self.time = time
