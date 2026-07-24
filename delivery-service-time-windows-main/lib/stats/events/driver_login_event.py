from .stats_event import StatsEvent


class DriverLoginEvent(StatsEvent):
    def __init__(self, time: float, driver_id: int):
        self.time = time
        self.driver_id = driver_id
