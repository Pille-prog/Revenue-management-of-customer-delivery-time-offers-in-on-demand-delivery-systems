from .stats_event import StatsEvent


class DeliveryDelayEvent(StatsEvent):
    def __init__(self, time: float, request_id: int, hours_of_delay: float):
        self.time = time
        self.request_id = request_id
        self.hours_of_delay = hours_of_delay
