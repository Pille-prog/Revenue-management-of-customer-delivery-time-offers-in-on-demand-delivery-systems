from lib.simulation.penalizer.rejection.base import RejectionPenalizer
from lib.simulation.penalizer.delay.base import DelayPenalizer
from lib.entities.request import Request


class Penalizer:
    def __init__(
        self,
        rejection_penalizer: RejectionPenalizer,
        delay_penalizer: DelayPenalizer
    ):
        self.rejection_penalizer = rejection_penalizer
        self.delay_penalizer = delay_penalizer


    def rejection_penalty(self, request: Request) -> float:
        return self.rejection_penalizer.penalty(request)


    def delay_penalty(self, hours_of_delay: float) -> float:
        return self.delay_penalizer.penalty(hours_of_delay)
