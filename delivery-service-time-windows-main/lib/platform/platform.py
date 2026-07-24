from time import perf_counter
from sortedcontainers import SortedList
from lib.entities.address import Address
from lib.entities.store import Store
from lib.entities.home import Home
from lib.entities.customer import Customer
from lib.entities.order import Order
from lib.entities.driver import Driver
from lib.entities.request import Request
from lib.elements.time_window import TimeWindow
from lib.elements.movement import Movement
from lib.events.event import Event
from typing import TextIO, List
from lib.route_plan.route_stop.base import RouteStop
from lib.route_plan.route import Route
from lib.events.decision_epoch.request_arrival_event import RequestArrivalEvent
from lib.events.decision_epoch.driver_login_event import DriverLoginEvent
from lib.events.simulation.driver_logout_event import DriverLogoutEvent
from lib.events.simulation.driver_departure_event import DriverDepartureEvent
from lib.events.simulation.driver_arrival_event import DriverArrivalEvent
from lib.events.simulation.pickup_event import PickupEvent
from lib.events.simulation.delivery_event import DeliveryEvent
from lib.policies.policy import Policy
from lib.simulation.parameters import SimulationParameters
from lib.state.state import State
from lib.stats.stats import Stats
from lib.events.parameters import (
    REQUEST_ARRIVAL, DRIVER_LOGIN, DRIVER_LOGOUT,
    DRIVER_DEPARTURE, DRIVER_ARRIVAL, PICKUP, DELIVERY)
from lib.elements.action import Action
import numpy as np


REQUESTS_CUTOFF_TIME = 16.0

class Platform:
    def __init__(self):
        self.state = State.initial()


    def load_realization(self, path: str):
        #En esta función se crean los eventos vacíos.
        self._reset()

        #Abrimos el archivo de texto y se lo pasamos a todas las funciones que cargan los datos.
        with open(path, 'r') as file:
            #print("Nombre del file", file)
            #Lo hace en orden, dado que esta recorriendo el archivo y sigue el orden que es stores, homes, customers y load_events.
            self._load_stores(file)
            self._load_homes(file)
            self._load_customers(file)
            self._load_events(file)

            self._load_mean_betas(file)
            self._load_driver_max_connection_time(file)


    def simulate(
        self,
        params: SimulationParameters,
        stats: Stats,
        policy: Policy,
        seed: int = None
    ):
        self.stats = stats
        self.stats.restart()

        self.params = params
        #Parametros de policy como allocators estan en otros scripts.
        self.policy = policy

        #Fija la semilla
        if seed is not None:
            np.random.seed(seed)
        

        #Se itera mientras existan eventos.
        while self.events:
            #Obtenemos el siguiente evento.
            #print("tiempo del episodio", self.state.time)
            #print(self.state.route_plan)
            #print(self.state.accumulated_cost)
            event = self._get_next_event()

            #Actualizamos el tiempo del episodio en el estado.
            self._update_time(event.time)

            #Se revisa el tipo de evento que es y se genera una acción en base a este evento.
            self._handle_event(event)
            #Crea un evento del siguiente departure.
            self._update_events_with_next_departure()

        # if self.state.orders:
        #     raise Exception("All orders must be delivered")


    @property
    def cost(self):
        return self.state.accumulated_cost


    def prelog_drivers(self):
        for event in reversed(self.events):
            if not isinstance(event, DriverLoginEvent):
                continue

            self._add_driver_to_state(event.driver)
            self.events.remove(event)


    # PRIVATE


    def _reset(self):
        self.state = State.initial()

        self.stores = {}
        self.homes = {}
        self.customers = {}

        PRIORITIES = {
            DRIVER_ARRIVAL: 6, 
            DELIVERY: 5,
            PICKUP: 4, 
            DRIVER_DEPARTURE: 3,
            DRIVER_LOGOUT: 2,
            REQUEST_ARRIVAL: 1,
            DRIVER_LOGIN: 0,
        }

        #Define self.events como una SortedList asi que cuando se añaden los elementos se añaden en orden y en prioridad definida.
        self.events: SortedList[Event] = SortedList(
            key=lambda event: [-event.time, PRIORITIES[event.code]]
        )


    ########### Load de datos de simulación ###############################
    #Cada linea de cada objeto tienda, home driver está compuesto por el siguiente string: (Nombre_objeto, id, posición x y posición y).
    #Para esto utiliza la clase address para guardar esos componentes en las clases correspondiente con el nombre del objeto (store, home).
    #Genera una clase que posee un id y así los identifica. Ahora bien, esta clase no la inicializa con un innit sino que utiliza un cls: class method para leer un archivo ver el innit y el cls llama al constructor luego crea la clase.

    #Iteramos para cada tienda.
    
    def _load_stores(self, file: TextIO):
        #lee el número de tiendas que se encuentra en la primera linea.
        num_stores = int(file.readline())
        #Guarda los ID.
        self.stores = {
            id: self._load_store(file.readline()) for id in range(num_stores)
        }

    #Guarda en cada diccionario en base al id los objetos de todo datos.
    def _load_store(self, file_line: str):
        #Guardamos el id y la posición de la tienda
        return Store.from_string(file_line)

    #Asocia
    def _load_homes(self, file: TextIO):
        num_homes = int(file.readline())
        #Guarda el id de la casa y asocia su location al id.
        self.homes = {
            id: self._load_home(file.readline()) for id in range(num_homes)
        }


    def _load_home(self, file_line: str):
        return Home.from_string(file_line)

    
    #Guardamos para todos los clientes id, beta0, beta1 y prob de aceptar (esto no posee la info de ubicación del cliente, eso está en Home).
    def _load_customers(self, file: TextIO):
        num_customers = int(file.readline())
        self.customers = {
            id: self._load_customer(file.readline()) for id in range(num_customers)
        }


    def _load_customer(self, file_line: str):
        #Guardamos id, beta0, beta1 y prob de aceptar (esto no posee la info de ubicación del cliente, eso está en Home).
        return Customer.from_string(file_line)

    #Esta función guarda los eventos mediante el uso de las otras funciones de carga de datos.
    def _load_events(self, file: TextIO):
        #Crea objetos de eventos 
        self._load_request_events(file)
        self._load_driver_events(file)


    def _load_request_events(self, file: TextIO):
        num_requests = int(file.readline())
        for _ in range(num_requests):
            self._load_request_event(file.readline())


    def _load_request_event(self, file_line: str):
        _, id, time, prob = file_line.strip().split(";")

        id = int(id)
        #Se escoge una tienda aleatoria para el request.
        store = self._choose_store(float(prob))
        #la posición de la casa con id = id.
        home = self.homes[id]
        #guardamos las caracteristicas del cliente que tiene ese id.
        customer = self.customers[id]

        #guardamos un objeto (clase) de tipo request con las caracteristicas del pedido.
        request = Request(id, store, home, customer)

        #le entregamos el tiempo en el que sucede el evento y las componentes del request. Crea un objeto evento de requestarrival.
        event = RequestArrivalEvent(float(time), request)
        #Agrega el evento (objeto de tipo clase con todas las componentes de un request event) a la lista de eventos.
        self.events.add(event)


    #Utiliza la función que carga una linea de driver events pero para todo el archivo.
    def _load_driver_events(self, file: TextIO):
        num_drivers = int(file.readline())
        for _ in range(num_drivers):
            self._load_driver_event(file.readline())

    #Guardamos los eventos de conexión o desconexión de los conductores indicados en el txt.
    def _load_driver_event(self, file_line: str):
        _, id, login_time, logout_time, prob = file_line.strip().split(";")

        store = self._choose_store(float(prob))
        #Guardamos en una clase las caracteristicas del conductor. (driver es una clase con el innit)
        driver = Driver(int(id), float(login_time), float(logout_time), store)

        #Guardamos en un objeto el objeto driver y su tiempo de login_time.
        login_event = DriverLoginEvent(float(login_time), driver)
        #Guardamos en otro objeto el objeto driver y logout_time
        logout_event = DriverLogoutEvent(float(logout_time), driver)

        #Estos dos eventos se separan en dos clases dado que son eventos distintos. Se añade a los eventos el login_event y el logut_event.
        self.events.add(login_event)
        self.events.add(logout_event)

    ########### Load de datos de simulación ###############################

    #Se escoge una tienda de forma aleatoria el request.
    def _choose_store(self, prob: float) -> Store:
        num_stores = len(self.stores)

        limits = [i/num_stores for i in range(num_stores + 1)]
        for index, (inf_lim, sup_lim) in enumerate(zip(limits, limits[1:])):
            if inf_lim <= prob <= sup_lim:
                return self.stores[index]


    def _update_events_with_next_departure(self):
        #Obtiene la ruta que iniciará primero su departure. Similar a lo que hice la tésis.
        earliest_departure_route = self._get_earliest_departure_route()

        if earliest_departure_route is None:
            return

        #Si no quedan eventos se añade el departure de la ruta como evento. Es un objeto driver_departure_event.
        #SIENTO QUE ESTO ES UN ERROR PORQUE SE LE PASA UN STOP A DRIVER DEPARTURE Y ESTE RECIBE UN OBJETO ADDRESS.
        if len(self.events) == 0:
            self.events.add(self._build_driver_departure_event(
                earliest_departure_route.departure_time,
                self.state.drivers[earliest_departure_route.id],
                earliest_departure_route.first_stop #Es el siguiente stop
            ))
            return

        #Si el tiempo es = al tiempo de esta ruta no se hace nada.
        if self.events[-1].time <= earliest_departure_route.departure_time:
            return

        #Se añade el evento 
        self.events.add(self._build_driver_departure_event(
            earliest_departure_route.departure_time,
            self.state.drivers[earliest_departure_route.id],
            earliest_departure_route.first_stop.address #Es un objeto address que tiene la posición del siguiente destino.
        ))


    def _get_earliest_departure_route(self) -> Route:
        #Obtiene la ruta que iniciará primero su departure.
        return self.state.route_plan.earliest_departure_route


    def _build_driver_departure_event(
        self,
        time: float,
        driver: Driver,
        address: Address
    ) -> DriverDepartureEvent:
        return DriverDepartureEvent(time, driver, address)


    def _get_next_event(self) -> Event:
        #Elimina de la lista el evento que será procesado y también lo entrega.
        return self.events.pop()

    #Actualiza el tiempo del episodio en el estado.
    def _update_time(self, time: float):
        self.state.set_time(time)


    def _handle_event(self, event: Event):
        handlers = {
            REQUEST_ARRIVAL: self._handle_request_arrival_event,
            DRIVER_LOGIN: self._handle_driver_login_event,
            DRIVER_LOGOUT: self._handle_driver_logout_event,
            DRIVER_DEPARTURE: self._handle_driver_departure_event,
            DRIVER_ARRIVAL: self._handle_driver_arrival_event,
            PICKUP: self._handle_pickup_event,
            DELIVERY: self._handle_delivery_event,
        }

        #Revisa que tipo de gatillante de evento es y en base a eso ve que hacer.
        handlers[event.code](event)

    #Basicamente lo que hace es que cuando llega un request este ofrece genera una acción. Donde ofrece una ventana de tiempo al cliente.
    #Si el cliente acepta la ventana de tiempo se añade el request como un order en el estado y se modifica la ruta. Si no, se rechaza el
    #request y se calcula la penalización por rechazo.
    def _handle_request_arrival_event(self, event: RequestArrivalEvent):
        #Guarda un objeto de tipo evento en la clase stats.
        self._log_stats_event('request-arrival', event.request)

        # self._reoptimize_and_log()
        #Guarda el request en el estado
        self._set_request(event.request)

        #Guarda un contador de tiempo
        t1 = perf_counter()

        #La política esoje una ventana de tiempo.
        time_window, No_Postponement_No_Vehicle, No_Postponement_Rej_Cost_Higher, No_Postponement_Other_Reason = self._offer_time_window()
        response_time = perf_counter() - t1

        #print(self.state.vehicle_inserted)
        #print(self.state.route_plan.routes[self.state.vehicle_inserted])
        #Guarda cuanto se demoró en ejecutar la función en ese evento.
        self._log_stats_event('response', response_time)

        #Guarda información de la ventana de tiempo ofrecida.
        if time_window is not None:
            self._log_stats_event(
                'time-window-offer',
                event.request,
                time_window,
                response_time
            )
        
        else:
            if No_Postponement_No_Vehicle == 1:
                self.stats.register_non_offered_time_window_due_to_no_drivers(self.state.time)
            elif No_Postponement_Rej_Cost_Higher == 1:
                self.stats.register_non_offered_time_window_due_to_large_cost(self.state.time)
            else:
                self.stats.register_non_offered_time_window_due_to_other_reasons(self.state.time)

        #Verifica si el cliente en cuestión acepta la ventana de tiempo ofrecida.
        if not self._is_customer_in_agreement_with_time_window(
            event.request.customer,
            time_window
        ):
            #Elimina el request del estado. (recordar que al inicio de la función se guarda este request en el estado).
            self._reject_request()

            #Se calcula la penalización por rechazo.
            penalty = self._calculate_rejection_penalty(event.request)
            #Se suma el costo acumulado en el estado este penalty.
            self.state.add_to_cost(penalty)

            #Guardamos la información de la penalización por rechazo en stats.
            self._log_stats_event('time-window-rejection', penalty)

            #Guardamos la probabilidad de aceptacion como 0 para entrenar el modelo.
            self.state.Client_Accepted_TW = 0.0

            return
        
        #Guardamos la probabilidad de aceptacion como 1 para entrenar el modelo.
        self.state.Client_Accepted_TW = 1

        #Si el cliente acepta la ventana de tiempo ofrecida, se añade como objeto order a la lista de órdenes del estado.
        #Este objeto contiene la tienda, la casa, el cliente y la ventana de tiempo ofrecida.
        self._accept_request_with_time_window(time_window)

        #Registra la acción que ya calculó al ofrecer la ventana de tiempo (la ruta). Esta se registra en el estado.
        action = self._allocate_order()
        #Suma el costo inmediato de la acción al costo acumulado del estado.
        if action.immediate_cost <0:
            print("action immediate cost is negative:", action.immediate_cost)

        self.state.add_to_cost(action.immediate_cost)

        self._log_stats_event('time-window-acceptance', event.request, action)


    def _log_stats_event(self, event: str, *args):
        loggers = {
            'driver-login': self._log_driver_login,
            'driver-logout': self._log_driver_logout,
            'request-arrival': self._log_request_arrival,
            'driver-movement': self._log_driver_movement,
            'time-window-offer': self._log_time_window_offer,
            'time-window-acceptance': self._log_time_window_acceptance,
            'time-window-rejection': self._log_time_window_rejection,
            'pickup': self._log_pickup,
            'delivery': self._log_delivery,
            'reoptimization': self._log_reoptimization,
            'response': self._log_response #Luego de ofrecer la ventana de tiempo.
        }

        loggers[event](*args)


    def _log_driver_login(self, driver: Driver):
        if self.state.time < REQUESTS_CUTOFF_TIME:
            self.stats.register_driver_login(self.state.time, driver.id)


    def _log_driver_logout(self, driver: Driver):
        self.stats.register_driver_logout(self.state.time, driver.id)


    def _log_request_arrival(self, request: Request):
        #Guarda un objeto de tipo evento en la clase stats.
        self.stats.register_request_arrival(self.state.time, request.id)


    def _log_driver_movement(self, driver: Driver, movement: Movement):
        if self.state.time < REQUESTS_CUTOFF_TIME:
            self.stats.register_driver_movement(
                self.state.time,
                driver.id,
                movement.travel_time
            )


    def _log_time_window_offer(
        self,
        request: Request,
        time_window: TimeWindow,
        response_time: float
    ):
        hours_ahead = time_window.corrected_by_time(self.state.time).end

        self.stats.register_time_window_offer(
            self.state.time,
            request.id,
            hours_ahead,
            response_time
        )

    #Cambiamos esta funcion para que reciba el delay directamente
    def _log_time_window_acceptance(self, request: Request, action: Action):
        is_assignment = action.insertion is not None
        delay = action.immediate_delay

        self.stats.register_time_window_acceptance(
            self.state.time,
            request.id,
            is_assignment
        )
        self.stats.register_delay_penalty(self.state.time, delay)


    def _log_time_window_rejection(self, penalty: float):
        self.stats.register_rejection_penalty(self.state.time, penalty)


    def _log_pickup(self, driver: Driver):
        self.stats.register_pickup(self.state.time, driver.id)


    def _log_delivery(self, driver: Driver, order: Order):
        hours_of_delay = max(0, self.state.time - order.time_window.end)

        self.stats.register_delivery(self.state.time, driver.id)
        self.stats.register_delivery_delay(
            self.state.time,
            order.id,
            hours_of_delay
        )


    def _log_reoptimization(self, cost: float, assigned_order_ids: List[int]):
        self.stats.register_delay_penalty(self.state.time, cost)
        for order_id in assigned_order_ids:
            self.stats.register_request_assignment(self.state.time, order_id)


    def _log_response(self, response_time: float):
        #Registra el tiempo de respuesta luego de ofrecer una ventana de tiempo al cliente y se crea un nuevo evento (estado pos-decisión).
        self.stats.register_response_time(self.state.time, response_time)


    def _reoptimize_and_log(self):
        #Se obtienen los ids de las órdenes que no están asignadas a ninguna ruta antes de la reoptimización.
        previous_unassigned_order_ids = self._get_unassigned_order_ids()
        #Se intenta asginar órdenes que fueron pospuestas a rutas.
        cost = self._reoptimize()
        #Se añade el nuevo costo
        self.state.add_to_cost(cost)
        posterior_unassigned_order_ids = self._get_unassigned_order_ids()

        #Se guardan las ordenes que fueron asignadas en al reoptimización.
        orders_that_were_assigned_ids = \
            set(previous_unassigned_order_ids) - set(posterior_unassigned_order_ids)
        self._log_stats_event('reoptimization', cost, orders_that_were_assigned_ids)


    def _reoptimize(self):
        return self.policy.reoptimize(self.state)

    #Obtiene los ids de las ordenes que no están asignadas a ninguna ruta.
    def _get_unassigned_order_ids(self) -> List[int]:
        return [
            order.id for order in self.state.orders.values()
            if not order.is_assigned
        ]


    def _set_request(self, request: Request):
        #Guarda el request en el estado
        self.state.set_request(request)


    def _offer_time_window(self) -> TimeWindow:
        #self.policy.offer_time_window(state) es llamado.
        #Invoca action = self.allocator.get_action(state)
        #Usa el time_windows_generator para generar las opciones de ventanas.
        #Evalúa cuál es la mejor según el costo (y los otros componentes como future_cost_estimator).
        #Devuelve un Action con la ventana elegida.
        return self.policy.offer_time_window(self.state)


    def _is_customer_in_agreement_with_time_window(
        self,
        customer: Customer,
        time_window: TimeWindow
    ) -> bool:
        #Si no se le ofrece una ventana de tiempo al cliente, no se acepta.
        if time_window is None:
            return False

        #Se obtiene el modelo de decisión del cliente para calcular la utilidad de la ventana de tiempo ofrecida (en base a los betas).
        decision_model = self.params.decision_model.for_customer(customer)
        customer_utility = decision_model.utility(
            time_window.corrected_by_time(self.state.time)
        )
        #Se calcula la probabilidad de aceptación del cliente en base a la utilidad de la ventana de tiempo ofrecida.
        return customer_utility > 1 - customer.probability_of_acceptance


    def _reject_request(self):
        self.state.delete_request()


    def _calculate_rejection_penalty(self, request: Request) -> float:
        return self.params.penalizer.rejection_penalty(request)


    def _accept_request_with_time_window(self, time_window: TimeWindow):
        self.state.accept_request_with_time_window(time_window)


    def _allocate_order(self) -> Action:
        return self.policy.allocate_order(self.state)

    
    def _handle_driver_login_event(self, event: DriverLoginEvent):
        #Se añade el driver al estado y se le asigna un objeto route vacío asociado a su id.
        self._add_driver_to_state(event.driver)
        #Guardamos información del driver-login en stats.
        self._log_stats_event('driver-login', event.driver)

        #self._reoptimize_and_log()


    def _add_driver_to_state(self, driver: Driver):
        self.state.add_driver(driver)


    def _handle_driver_logout_event(self, event: DriverLogoutEvent):
        #Se remueve el driver del estado.
        self._remove_driver_from_state(event.driver)
        self._log_stats_event('driver-logout', event.driver)


    def _remove_driver_from_state(self, driver: Driver):
        self.state.remove_driver(driver)


    def _handle_driver_departure_event(self, event: DriverDepartureEvent):
        #Calcula el travel time entre la posición del driver y el destino.
        movement = self._build_movement(event.driver.address, event.address)
        #Obtiene la siguiente parada. Esto es un objeto RouteStop y dentro posee un objeto order.
        stop = self._step_route_for_driver(event.driver)

        #Crea un evento de llegada del driver a la parada. Es un objeto de tipo driver_arrival_event. Posee la información del tiempo de llegada.
        event = self._build_driver_arrival_event(
            movement.arrival_time,
            event.driver,
            event.address,
            stop.order
        )
        #Actualiza en el objeto driver el movimiento que realiza. Es decir, su posición ahora es el destino al que va.
        self._execute_driver_movement(event.driver, movement)

        #Se añade como evento el evento de llegada del driver a la parada.
        self.events.add(self._build_driver_arrival_event(
            movement.arrival_time,
            event.driver,
            event.address,
            stop.order
        ))


    def _build_movement(self, origin: Address, destiny: Address) -> Movement:
        travel_time = self._calculate_travel_time(origin, destiny)

        return Movement(
            origin,
            destiny,
            self.state.time,
            self.state.time + travel_time
        )


    def _calculate_travel_time(self, origin: Address, destiny: Address) -> float:
        #Calcula travel_time entre dos direcciones.
        return self.params.travel_times_calculator.calculate(
            origin.location,
            destiny.location
        )


    def _execute_driver_movement(self, driver: Driver, movement: Movement):
        driver.execute_movement(movement)
        self._log_stats_event('driver-movement', driver, movement)


    def _build_driver_arrival_event(
        self,
        time: float,
        driver: Driver,
        address: Address,
        order: Order
    ) -> DriverArrivalEvent:
        return DriverArrivalEvent(time, driver, address, order)


    def _handle_driver_arrival_event(self, event: DriverArrivalEvent):
        #Si el conductor llega a una tienda se crea un evento de pickup
        if isinstance(event.address, Store):
            self.events.add(self._build_pickup_event(
                self.state.time,
                event.driver,
                event.order
            ))
        #Si el conductor llega a una casa se crea un evento de delivery.
        else:
            self.events.add(self._build_delivery_event(
                self.state.time,
                event.driver,
                event.order
            ))


    def _step_route_for_driver(self, driver: Driver) -> RouteStop:
        return self.state.route_plan.step_route_for_driver(driver)


    def _build_pickup_event(
        self,
        time: float,
        driver: Driver,
        order: Order
    ) -> PickupEvent:
        return PickupEvent(time, driver, order)


    def _build_delivery_event(
        self,
        time: float,
        driver: Driver,
        order: Order
    ) -> DeliveryEvent:
        return DeliveryEvent(time, driver, order)


    def _handle_pickup_event(self, event: PickupEvent):
        #Se guarda en el objeto driver el pedido que recogió.
        self._execute_driver_pickup(event.driver, event.order)
        #Se guarda la info del pickup
        self._log_stats_event('pickup', event.driver)


    def _execute_driver_pickup(self, driver: Driver, order: Order):
        #Esto se ejecuta en la clase driver del conductor que llegó al pickup. Se guarda el id del orden dentro de lo que tiene esta clase.
        # Es como si el vehículo cargara con la orden dentro del vehículo. 
        driver.execute_pickup(order)


    def _handle_delivery_event(self, event: DeliveryEvent):
        self._execute_driver_delivery(event.driver, event.order)

        self._log_stats_event('delivery', event.driver, event.order)


    def _execute_driver_delivery(self, driver: Driver, order: Order):
        #Cuando el driver entrega el pedido, se elimina el pedido tanto del objeto conductor.
        driver.execute_delivery(order)
        #Esto elimina el objeto order del estado.
        self._remove_order_from_state(order)


    def _remove_order_from_state(self, order: Order):
        self.state.remove_order(order)
    
    def _load_mean_betas(self, file: TextIO):
        """
        Lee la línea final del archivo con el formato:
        AVG_BETAS;beta0_mean;beta1_mean
        y guarda esos valores en el estado.
        """
        line = file.readline().strip()
        if not line:
            return  # o lanzar excepción si debe existir siempre

        parts = line.split(";")
        if parts[0] != "AVG_BETAS":
            raise ValueError(f"Se esperaba una línea AVG_BETAS, pero se leyó: {line}")

        beta0_mean = float(parts[1])
        beta1_mean = float(parts[2])

        # Guardar en el estado
        self.state.set_mean_betas(beta0_mean, beta1_mean)

    def _load_driver_max_connection_time(self, file: TextIO):
        """
        Lee la línea con el formato:
        DRIVER_MAX_CONNECTION_TIME;value
        y lo guarda en el estado.
        """
        line = file.readline().strip()
        if not line:
            return

        parts = line.split(";")
        if parts[0] != "DRIVER_MAX_CONNECTION_TIME":
            raise ValueError(
                f"Se esperaba DRIVER_MAX_CONNECTION_TIME pero se leyó: {line}"
            )

        driver_max_connection_time = float(parts[1])
        self.state.set_driver_max_connection_time(driver_max_connection_time)