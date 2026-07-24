from .stats_event import StatsEvent


class RejectionPenaltyEvent(StatsEvent):
    def __init__(self, time: float, penalty: float):
        self.time = time
        self.penalty = penalty
