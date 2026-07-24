from lib.simulation.travel_times_calculator.base import TravelTimesCalculator
from lib.elements.location import Location


class EuclideanDistanceTravelTimesCalculator(TravelTimesCalculator):
    def __init__(self, multiplier=1, service_time=5/60):
        super().__init__(multiplier)

        #Tiempo de serivicio son 5 minutos.
        self.service_time = service_time


    def calculate(self, location1: Location, location2: Location):
        #Calcula la diferencia entre dos objetos ubicaciones
        diff = location1 - location2
        #Calcula el travel time de forma euclideana
        travel_time =  round(self.multiplier * (diff.x**2 + diff.y**2)**0.5, 2)
        #En el momento que llega a la posicion deja de sumarle el service time.
        if location1 is not location2:
            travel_time += self.service_time

        return travel_time
