from lib.entities.request import Request


class RejectionPenalizer:
    def penalty(self, request: Request) -> float:
        raise NotImplementedError
