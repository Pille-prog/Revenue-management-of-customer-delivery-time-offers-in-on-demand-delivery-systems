from typing import List, Tuple

#Objeto schedule de una ruta.
class RouteSchedule:
    def __init__(
        self,
        departure_time: float,
        stop_arrival_times: List[float],
        stop_departure_times: List[float]
    ):
        self.departure_time = departure_time
        self.stop_arrival_times = stop_arrival_times
        self.stop_departure_times = stop_departure_times


    @property
    def visit_times(self) -> List[Tuple[float, float]]:
        return list(zip(self.stop_arrival_times, self.stop_departure_times))


    @classmethod
    def from_route(cls, route):
        arrival_times = []
        departure_times = []
        #Para cada parada en la ruta, se obtienen los tiempos de llegada y salida.
        for stop in route:
            
            arrival_times.append(stop.arrival_time)
            departure_times.append(stop.departure_time)

        return cls(route.departure_time, arrival_times, departure_times)


    def __repr__(self):
        s = f"RouteSchedule[{self.departure_time}"
        for arr, dep in zip(self.stop_arrival_times, self.stop_departure_times):
            s += f" -> [{arr:.2f}, {dep:.2f}]"
        return s + "]"
