class Event:
    def __init__(self, time: float, *args):
        self.time = time


    @property
    def code(self):
        raise NotImplementedError

    @property
    def requires_decision(self):
        raise NotImplementedError
