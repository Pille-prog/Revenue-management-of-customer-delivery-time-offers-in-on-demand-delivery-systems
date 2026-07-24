from typing import Dict
from lib.entities.order import Order
from lib.entities.driver import Driver
from lib.route_plan.route_plan import RoutePlan
from lib.route_plan.route import Route
from lib.elements.insertion import Insertion
from lib.elements.time_window import TimeWindow
from lib.entities.request import Request


class State:
    def __init__(
        self,
        accumulated_cost: float,
        time: float,
        orders: Dict[int, Order],
        drivers: Dict[int, Driver],
        route_plan: RoutePlan,
        request: Request = None
    ):
        self.accumulated_cost = accumulated_cost
        self.time = time
        self.orders = orders
        self.drivers = drivers
        #Las rutas tienen el driver id y su ruta. La ruta es un objeto tipo Route.
        self.route_plan = route_plan
        self.request = request


        self.Client_Accepted_TW = 0
        self.TW_Inserted = None
        self.vehicle_inserted = None

    @classmethod
    def initial(cls):
        return cls(0.0, 0.0, {}, {}, RoutePlan(), None)


    def add_to_cost(self, cost: float):
        self.accumulated_cost += cost


    def set_time(self, time: float):
        self.time = time


    def set_request(self, request: Request):
        self.request = request


    def delete_request(self):
        self.request = None


    def accept_request_with_time_window(self, time_window: TimeWindow):
        #Guarda el request que fue aceptado en el estado como un objeto order.
        order = Order.from_request_and_time_window(self.request, time_window)
        #Se añade a la lista de ordenes (objetos order).
        self._add_order(order)
        self.delete_request()


    def remove_order(self, order: Order):
        del self.orders[order.id]


    def add_driver(self, driver: Driver):
        if driver.id in self.drivers:
            raise Exception("Driver is already in state")

        self.drivers[driver.id] = driver
        self.route_plan.create_route_for_driver(driver)


    def remove_driver(self, driver: Driver):
        if len(driver.loaded_orders) > 0:
            raise Exception("Driver cannot log out with loaded orders")

        del self.drivers[driver.id]
        self.route_plan.delete_route_for_driver(driver)


    def set_departure_time_for_driver(self, driver: Driver, time: float):
        route = self.get_route_for_driver(driver)
        route.set_departure_time(time)


    def get_route_for_driver(self, driver: Driver) -> Route:
        return self.route_plan[driver.id]


    def get_driver_for_route(self, route: Route) -> Driver:
        return self.drivers[route.id]


    def route_is_in_movement(self, route: Route) -> bool:
        driver = self.drivers[route.id]
        return self._driver_is_in_movement(driver)


    @property
    def unassigned_orders(self) -> Dict[int, Order]:
        return {id: order for id, order in self.orders.items() if not order.is_assigned}


    def _driver_is_in_movement(self, driver: Driver) -> bool:
        return driver.readiness_time > self.time


    def execute_insertion(self, insertion: Insertion):
        #Una inserción llevada asociada un pickup_stop y un delivery_stop.
        self.route_plan.insert(insertion)
        self.orders[insertion.order.id].assign_to_route(insertion.route)



    def undo_insertion(self, insertion: Insertion):
        self.route_plan.extract(insertion)
        self.orders[insertion.order.id].unassign()


    def _add_order(self, order: Order):
        if order in self.orders:
            raise Exception("Order already in state")

        self.orders[order.id] = order


    def __repr__(self):
        orders = ""
        for order in self.orders.values():
            orders += f"\n  - {order}"

        drivers = ""
        for driver in self.drivers.values():
            drivers += f"\n  - {driver} -> {[id for id in driver.loaded_orders]}"

        s = (
            f"State:"
            f"\n- Time: {self.time:.2f}"
            f"\n- Orders: {orders}"
            f"\n- Drivers: {drivers}"
            f"\n- {self.route_plan}"
        )

        if self.request is not None:
            s += f"\n- {self.request}"

        return s
    
    def set_mean_betas(self, beta_0_mean: float, beta_1_mean: float): 
        self.mean_beta_0 = beta_0_mean 
        self.mean_beta_1 = beta_1_mean 
    
    def get_mean_betas(self): 
        return self.mean_beta_0, self.mean_beta_1
    
    def set_driver_max_connection_time(self, driver_max_connection_time: float):
        self.driver_max_connection_time = driver_max_connection_time
    
    def get_driver_max_connection_time(self) -> float:
        return self.driver_max_connection_time
