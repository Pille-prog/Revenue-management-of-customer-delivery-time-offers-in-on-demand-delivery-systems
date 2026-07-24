from typing import List
from lib.route_plan.route_stop.base import RouteStop
from lib.route_plan.route_stop.pickup_stop import PickupStop
from lib.route_plan.route_stop.delivery_stop import DeliveryStop
from lib.entities.order import Order
from lib.route_plan.route_schedule import RouteSchedule


class Route:
    def __init__(self, id: int):
        #id del conductor.
        self.id = id
        #Lista de paradas que son objetos RouteStop.
        self.stops: List[RouteStop] = []
        #Hora de salida de la ruta.
        self.departure_time: float = float('inf')


    @classmethod
    def build_pickup_stop(self, order: Order) -> RouteStop:
        return PickupStop(order)


    @classmethod
    def build_delivery_stop(self, order: Order) -> RouteStop:
        return DeliveryStop(order)


    @property
    def first_stop(self) -> RouteStop:
        #Obtiene la primera parada
        return self.stops[0]


    @property
    def last_stop(self) -> RouteStop:
        return self.stops[-1]


    @property
    def end_time(self) -> float:
        if len(self) > 0:
            return self.last_stop.arrival_time
        return None


    def insert_stop(self, stop: RouteStop, index: int):
        self.stops.insert(index, stop)


    def remove_stop(self, index: int):
        self.stops.pop(index)


    def pop_next_stop(self) -> RouteStop:
        #Elimina el siguiente stop al que va.
        stop = self.stops.pop(0)
        
        self.set_departure_time(stop.departure_time)

        return stop


    def set_departure_time(self, departure_time: float):
        #Se le asigna el departure time de la ruta.
        self.departure_time = departure_time


    @property
    def schedule(self) -> RouteSchedule:
        return RouteSchedule.from_route(self)


    def set_schedule(self, schedule: RouteSchedule):
        self.departure_time = schedule.departure_time

        for stop, stop_arrival_time, stop_departure_time in zip(
            self.stops, schedule.stop_arrival_times, schedule.stop_departure_times
        ):
            stop.set_arrival_time(stop_arrival_time)
            stop.set_departure_time(stop_departure_time)


    def __getitem__(self, index: int):
        return self.stops[index]


    def __len__(self):
        return len(self.stops)


    def __iter__(self):
        self.current_index = 0
        return self


    def __next__(self) -> RouteStop:
        if self.current_index >= len(self.stops):
            raise StopIteration

        stop = self.stops[self.current_index]
        self.current_index += 1

        return stop


    def __repr__(self):
        return f"Route[{self.id}]: [{self.departure_time:.2f}] -> {[stop for stop in self.stops]}"
