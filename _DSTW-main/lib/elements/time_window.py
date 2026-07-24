class TimeWindow:
    """
    La ventana de tiempo, tiene su tiempo de inicio y fin
    """

    def __init__(self, beginning: float, end: float):
        self.beginning = beginning
        self.end = end

    def corrected_by_time(self, time):
        return TimeWindow(self.beginning - time, self.end - time)

    def __eq__(self, other):
        return other[0] == self[0] and other[1] == self[1]

    def __getitem__(self, index: int) -> float:
        return [self.beginning, self.end][index]

    def __repr__(self):
        return f"[{self.beginning:.2f}, {self.end:.2f}]"
