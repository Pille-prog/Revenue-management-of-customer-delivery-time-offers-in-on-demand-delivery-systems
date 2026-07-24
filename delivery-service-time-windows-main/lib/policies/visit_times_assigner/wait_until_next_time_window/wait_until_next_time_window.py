from lib.policies.visit_times_assigner.base import VisitTimesAssigner
from lib.entities.driver import Driver
from lib.state.state import State
from lib.route_plan.route_stop.base import RouteStop
from lib.route_plan.route import Route


class WaitUntilNextTimeWindowVisitTimesAssigner(VisitTimesAssigner):
    def assign_departure_time(self, route: Route, state: State):
        driver = state.get_driver_for_route(route)

        if len(route) == 0:
            if route.departure_time != float('inf'):
                raise Exception("Departure time for empty route is not inf")
            return
        
        #El vehículo va en cuanto termine de ir a la posición que ya fue asignada. A menos que no haya sido asignada niguna posición.
        #Considera ademas cuando se abre la ventan de tiempo del cliente.
        departure_time = self._earliest_departure_time(driver, state)
        #Se le asigna el departure time al objeto route.
        state.set_departure_time_for_driver(driver, departure_time)


    def assign_first_arrival_time(self, route: Route, state: State):
        if len(route) == 0:
            return
        
        #Obtiene el conductor de la ruta
        driver = state.get_driver_for_route(route)

        #Calcula el travel time (euclideano y le suma service time)
        travel_time = self._get_travel_time(driver, route.first_stop)
        #El tiempo de llegada es el travel time + el tiempo de salida.
        arrival_time = route.departure_time + travel_time

        #Se asigna el tiempo de llegada a la primera parada, esto se hace en el objeto RouteStop.
        #Recordar que el objeto Route tiene una lista de paradas (objeto RouteStop).
        route.first_stop.set_arrival_time(arrival_time)


    def assign_visit_times(self, route: Route, state: State):
        if len(route) == 0:
            return

        #Recorre haciendo un emparejado (stop0, stop1), (stop1, stop2), ...., (stopN, stopN+1).
        #Recordar que recorre objetos RouteStop.
        for origin, destiny in zip(route, route[1:]):
            #Asignan los tiempos de salida y tiempos de llegada a cada parada de la ruta.
            self._assign_visit_times_to_pair_of_stops(origin, destiny)

        #Se setea el tiempo de salida de la última posición a infinito.
        route.last_stop.set_departure_time(float('inf'))

    def _print_travel_times(self, route: Route, state: State):
        travel_time_2 = 0.0
        last_dep = route.departure_time
        travel_time_2 += route.first_stop.arrival_time - route.departure_time
        for origin, destiny in zip(route, route[1:]):
            #Asignan los tiempos de salida y tiempos de llegada a cada parada de la ruta.
            travel_time_2 += self._get_travel_time(origin, destiny)
        
        print("id de ruta", route.id, "Travel time calculado por funcion anterior", travel_time_2)


    def _assign_visit_times_to_pair_of_stops(self, origin: RouteStop, destiny: RouteStop):
        #Calcula travel time + service time entre par de ubicaciones.
        travel_time = self._get_travel_time(origin, destiny)
        #Calcula el inicio de la ventana de tiempo del cliente al que va. A menos que sea pickup. 
        earliest_arrival_time = self._earliest_arrival_time(destiny)

        #Earliness departure time es el máximo entre el tiempo en que llega al origen. (tiene que haber llegado primero al origen).
        #O sale cuando puede llegar justo a la apertura de la ventana de tiempo.
        earliest_departure_time = max(
            origin.arrival_time,
            earliest_arrival_time - travel_time
        )

        #llega sumando el tiempo de minimo de salir y el travel time para recorrer. El travel time suma el tiempo de servicio.
        arrival_time = earliest_departure_time + travel_time

        #Se cambia el tiempo de salida del RouteStop origin.
        origin.set_departure_time(earliest_departure_time)
        #Se cambia el tiempo de arrivo al RouteStop destino.
        destiny.set_arrival_time(arrival_time)


    def _earliest_arrival_time(self, stop: RouteStop) -> float:
        if stop.is_pickup:
            return -float('inf')

        time_window_beginning, _ = stop.order.time_window
        return time_window_beginning


    def _earliest_departure_time(self, driver: Driver, state: State) -> float:
        #Está listo en el minuto que llegue perfecto al inicio de la ventana de tiempo o cuando se desocupa el conductor.
        #Esto me parece que hace que el conductor no se teletransporte, dado que el vehículo primero va al cliente o tienda
        #A la cual ya fue asignada como siguiente y luego iría a la siguiente tienda o cliente que se le da como posición 0.
        return max(
            self._earliest_departure_driver_wise(driver, state),
            self._earliest_departure_time_window_wise(driver, state)
        )


    def _earliest_departure_driver_wise(self, driver: Driver, state: State) -> float:
        #El readiness considera el ir al cliente asignado y su servicio de tiempo
        return max(state.time, driver.readiness_time)


    def _earliest_departure_time_window_wise(self, driver: Driver, state: State) -> float:
        route = state.get_route_for_driver(driver)

        if route.first_stop.is_pickup:
            return -float('inf')

        travel_time = self._get_travel_time(driver, route.first_stop)
        time_window_beginning, _ = route.first_stop.order.time_window

        return time_window_beginning - travel_time
