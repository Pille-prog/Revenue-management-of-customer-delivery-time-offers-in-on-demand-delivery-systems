from .stats_event import StatsEvent


class DriverMovementEvent(StatsEvent):
    def __init__(self, time: float, driver_id: int, hours_of_travel: float):
        self.time = time
        self.driver_id = driver_id
        self.hours_of_travel = hours_of_travel
