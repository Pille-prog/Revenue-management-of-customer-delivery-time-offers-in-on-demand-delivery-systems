class LinearDelayPenalizer:
    def __init__(self, penalization_per_hour: float):
        self.penalization_per_hour = penalization_per_hour


    def penalty(self, hours_of_delay: float):
        return self.penalization_per_hour * hours_of_delay
