from lib.events.event import Event


class SimulationEvent(Event):
    @property
    def requires_decision(self):
        return False
