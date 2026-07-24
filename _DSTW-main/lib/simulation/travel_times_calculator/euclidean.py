from lib.simulation.travel_times_calculator.base import TravelTimesCalculator
from lib.elements.location import Location


class EuclideanDistanceTravelTimesCalculator(TravelTimesCalculator):
    def __init__(self, *args):
        super().__init__(*args)

        self.cache = {}


    def calculate(self, location1: Location, location2: Location):
        diff = location1 - location2

        key = ((location1.x, location1.y), (location2.x, location2.y))
        if key in self.cache:
            return self.cache[key]

        travel_time = round(self.multiplier * (diff.x**2 + diff.y**2)**0.5, 2)
        self.cache[key] = travel_time

        return travel_time
