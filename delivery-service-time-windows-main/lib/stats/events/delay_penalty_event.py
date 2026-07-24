from .stats_event import StatsEvent


class DelayPenaltyEvent(StatsEvent):
    def __init__(self, time: float, penalty: float):
        self.time = time
        self.penalty = penalty
