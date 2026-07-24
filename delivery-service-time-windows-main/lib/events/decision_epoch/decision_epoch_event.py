from lib.events.event import Event


class DecisionEpochEvent(Event):
    @property
    def requires_decision(self):
        return True
