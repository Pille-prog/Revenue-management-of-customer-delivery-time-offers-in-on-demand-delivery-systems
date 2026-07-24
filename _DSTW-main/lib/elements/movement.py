from lib.entities.address import Address


class Movement:
    def __init__(
        self,
        origin: Address,
        destiny: Address,
        departure_time: float,
        arrival_time: float
    ):
        self.origin = origin
        self.destiny = destiny

        if arrival_time < departure_time:
            raise Exception("Arrival time cannot be earlier than departure time")

        self.departure_time = departure_time
        self.arrival_time = arrival_time


    @property
    def travel_time(self):
        return self.arrival_time - self.departure_time


    def __repr__(self):
        return (f"Movement[{self.departure_time} | {self.origin}"
                f" -> {self.destiny} | {self.arrival_time}]")
