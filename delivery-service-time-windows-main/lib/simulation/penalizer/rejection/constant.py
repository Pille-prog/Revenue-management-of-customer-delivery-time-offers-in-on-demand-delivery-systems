from lib.simulation.penalizer.rejection.base import RejectionPenalizer
from lib.entities.request import Request



class ConstantRejectionPenalizer(RejectionPenalizer):
    def __init__(self, penalization: float):
        self.penalization = penalization


    def penalty(self, request: Request) -> float:
        return self.penalization
