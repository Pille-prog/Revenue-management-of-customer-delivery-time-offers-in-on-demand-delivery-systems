class Event:
    """
    Cada evento tiene un en tiempo asociado de ocurrencia
    """

    def __init__(self, time: float, *args):
        self.time = time

    @property
    def code(self):
        raise NotImplementedError

    @property
    def requires_decision(self):
        raise NotImplementedError
