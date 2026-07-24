from .base import StateFeaturesExtractor
from lib.state.state import State
from typing import List, Tuple, Dict
from lib.entities.driver import Driver
from lib.entities.order import Order
import numpy as np

REQUESTS_CUTOFF_TIME = 16.0


class StateFeaturesExtractorV1(StateFeaturesExtractor):
    def extract(self, state: State) -> List[float]:
        self._set_state(state)

        time_until_cutoff = self._get_time_until_cutoff()
        number_of_drivers = self.calculate_number_of_drivers()
        total_slack, slack_per_route_list, total_clients, total_travel_time, mean_slack, std_slack = self.mean_var_travel_time_per_route()
        mean_logged_in_time, total_logged_in_time = self._calculate_driver_logged_in_time()
        slack_times_login_180_2, slack_times_login_240_2 = self._calculate_slack_times_driver_login_2(slack_per_route_list, total_logged_in_time)

        mean_total_TW_width, std_TW_width, total_TW_width = self._calculate_mean_TW_width()


        #total_TW_Width_60, total_TW_Width_120, total_TW_Width_180, total_TW_Width_240, TW_Width_times_login_60, TW_Width_times_login_120, TW_Width_times_login_180, TW_Width_times_login_240 = self._calculate_slack_times_driver_login(TW_width_per_route, total_logged_in_time)

        #Poisson arrival 

        return [
            time_until_cutoff,#/16,
            mean_slack,
            std_slack,
            mean_total_TW_width,#/3,
            std_TW_width,
            total_clients/number_of_drivers if number_of_drivers > 0 else 0.0,
            total_clients,
            (slack_times_login_180_2 + slack_times_login_240_2),#/2,#/3,
            total_travel_time/number_of_drivers if number_of_drivers > 0 else 0.0
        ]

    @property
    def features(self) -> List[str]:
        return [        
            "time_until_cutoff",
            "mean slack",
            "std slack",
            "mean total TW width",
            "std TW width",
            "avg number of clients per driver",
            "total number of clients",
            "slack times login last two positions",
            "avg travel time per driver"
        ]


    def _set_state(self, state: State):
        self.state = state


    def _get_time_until_cutoff(self) -> float:
        return max(0.0, REQUESTS_CUTOFF_TIME - self.state.time)


    def _get_drivers_free_time(self) -> float:
        free_time_list = [
            self._get_driver_free_time(driver)
            for driver in self.state.drivers.values()
        ]
        #print(f"Free time list: {free_time_list}")
        total_free_time = sum(free_time_list)
        min_free_time = min(free_time_list) if free_time_list else 0.0
        mean_free_time = np.mean(free_time_list) if free_time_list else 0.0
        std_free_time = np.std(free_time_list) if free_time_list else 0.0
        #print("Total free time calculado anteriormente", total_free_time)

        return total_free_time, min_free_time, mean_free_time, std_free_time


    def _get_driver_free_time(self, driver: Driver) -> float:
        return sum([
            self._get_driver_free_time_inside_route(driver),
            self._get_driver_free_time_at_end_of_route(driver)
        ])


    def _get_drivers_free_time_inside_route(self) -> float:
        return sum([
            self._get_driver_free_time_inside_route(driver)
            for driver in self.state.drivers.values()
        ])


    def _get_driver_free_time_inside_route(self, driver: Driver) -> float:
        route = self.state.route_plan[driver.id]

        if len(route) == 0:
            return 0.0

        free_time = 0.0

        availability_time = max(self.state.time, driver.readiness_time)
        wait_time_at_initial_stop = route.departure_time - availability_time
        free_time += wait_time_at_initial_stop

        for stop in route.stops[:-1]:
            wait_time_at_stop = stop.departure_time - stop.arrival_time
            free_time += wait_time_at_stop

        return free_time


    def _get_drivers_free_time_at_end_of_route(self) -> float:
        return sum([
            self._get_driver_free_time_at_end_of_route(driver)
            for driver in self.state.drivers.values()
        ])


    def _get_driver_free_time_at_end_of_route(self, driver: Driver) -> float:
        route = self.state.route_plan[driver.id]

        if len(route) == 0:
            return driver.logout_time - max(self.state.time, driver.readiness_time)
        return driver.logout_time - route.last_stop.arrival_time


    def _get_unassigned_orders_in_times_until_deadlines_cohort(
        self,
        cohort: Tuple[float, float]
    ) -> Dict[int, Order]:
        beg, end = cohort
        times_until_deadlines = self._get_unassigned_orders_times_until_deadlines()

        return [
            self.state.orders[id]
            for id, time_until_deadline in times_until_deadlines.items()
            if beg < time_until_deadline <= end
        ]


    def _get_unassigned_orders_times_until_deadlines(self):
        return {
            order.id: self._get_order_time_until_deadline(order)
            for order in self._get_unassigned_orders()
        }


    def _get_unassigned_orders(self) -> List[Order]:
        return [
            order for order in self.state.orders.values()
            if not order.is_assigned
        ]


    def _get_order_time_until_deadline(self, order: Order) -> float:
        return round(order.time_window.end - self.state.time, 2)

    def _calculate_delivery_flexibility_Ulmer(self):
        slack_list = []
        cont_clientes = 0
        route_tightness = []
        arrival = 0
        #earliness_tw = []
        #delay_tw = []
        for driver in self.state.drivers.values():
            slack = 0.0
            route = self.state.route_plan[driver.id]
            min_tightness = float('inf')
            cont = 0
            if route.departure_time == float('inf'):
                continue

            for stop in route.stops:
                if stop.type == "Delivery":
                    arrival_time = stop.arrival_time
                    end_tw = stop.order.time_window.end
                    slack += max(0.0, end_tw - arrival_time)
                    min_tightness = min(min_tightness, end_tw - arrival_time)
                    #print("TW", stop.order.time_window, "slack", max(0.0, end_tw - arrival_time), "arrival_time", arrival_time)
                    cont += 1
                    cont_clientes += 1
                    #earliness_tw.append(max(0,stop.order.time_window.beginning))
                    #delay_tw.append(max(0, end_tw))
                    arrival = stop.arrival_time


            if min_tightness != float('inf'):
                route_tightness.append(min_tightness)

            if cont > 0:
                slack_list.append(slack)

        if not slack_list:
            return 0.0, 0.0, 0.0, 0.0, cont_clientes, [], 0
        
        #print("slack list", slack_list)

        mean_tightness = np.mean(route_tightness) if route_tightness else 0.0

        total_mean_slack_time = np.mean(slack_list)
        #print(total_mean_slack_time)
        total_var_slack_time = np.var(slack_list)
        min_slack_time = np.min(slack_list)
        max_slack_time = np.max(slack_list)


        #mean_earliness_tw = np.mean(earliness_tw)
        #mean_delay_tw = np.mean(delay_tw)
        return total_mean_slack_time, total_var_slack_time, min_slack_time, max_slack_time, cont_clientes, slack_list, mean_tightness

    def _calculate_mean_and_var_of_destinations_in_each_route(self) -> Tuple[float, float]:
        number_routes = 0
        square_root_list = []
        cont = 0

        for driver in self.state.drivers.values():
            route = self.state.route_plan[driver.id]
            #print(route)
            if route.departure_time != float('inf'):
                num_destinations = len(route.stops)
                square_root_list.append(num_destinations)
            
            
            else:
                square_root_list.append(0.0)
            
            number_routes += 1
        
        #print(square_root_list)

        if number_routes == 0:
            #print("No active routes")
            return (0.0, 0.0)

        mean = np.mean(square_root_list)
        std = np.std(square_root_list)

        return (mean, std)

    def calculate_number_of_drivers(self) -> int:
        #print(self.state.route_plan)
        #print("numero de conductores", len(self.state.drivers))
        return len(self.state.drivers)
    
    def mean_var_travel_time_per_route(self):
        slack_list = []
        slack_per_route_list = []
        total_clients = 0
        total_travel_time = 0
        travel_time_list = []

        for driver in self.state.drivers.values():
            slack_per_route = 0
            route = self.state.route_plan[driver.id]
            last_dep = route.departure_time
            travel_time = 0
            if last_dep != float('inf'):
                num_destinations = len(route.stops)
                for stop in route.stops:
                    if last_dep == float('inf'):
                        break
                    
                    
                    travel_time += stop.arrival_time -  last_dep
                    last_dep = stop.departure_time
                    
                    #print(travel_time)

                    if stop.type == "Delivery":
                        slack_list.append(stop.order.time_window.end - stop.arrival_time)
                        #if stop.order.time_window.end <= driver.logout_time:
                        #    slack_list.append(stop.order.time_window.end - stop.arrival_time)
                        
                        #else:
                        #    slack_list.append(driver.logout_time - stop.arrival_time)
                        
                        slack_per_route += stop.order.time_window.end - stop.arrival_time
                        total_clients += 1
                        #tw_beggining.append(max(stop.order.time_window.beginning, self.state.time))
                        #tw_width.append(stop.order.time_window.end - max(stop.order.time_window.beginning, self.state.time))

                slack_per_route_list.append(slack_per_route)
                total_travel_time += travel_time
                travel_time_list.append(travel_time)

            else:
                slack_per_route_list.append(0)


        #print(total_travel_time)
        #print("suma slack list", np.sum(slack_list), "suma slack list 2", np.sum(slack_per_route_list))

        total_slack = np.sum(slack_list)

        mean_slack = np.mean(slack_list) if slack_list else 0.0
        std_slack = np.std(slack_list) if slack_list else 0.0


        


        return total_slack, slack_per_route_list, total_clients, total_travel_time, mean_slack, std_slack

    def _calculate_mean_TW_width(self):
        TW_width_list = []
        for driver in self.state.drivers.values():
            route = self.state.route_plan[driver.id]
            route_TW_width = 0
            for stop in route.stops:
                if stop.type == "Delivery":
                    time_window_width = stop.order.time_window.end - max(stop.order.time_window.beginning, self.state.time)
                    route_TW_width += time_window_width
                    TW_width_list.append(time_window_width)


        mean_total_TW_width = np.mean(TW_width_list) if TW_width_list else 0.0
        std_TW_width = np.std(TW_width_list) if TW_width_list else 0.0
        total_TW_width = np.sum(TW_width_list) if TW_width_list else 0.0
        return mean_total_TW_width, std_TW_width, total_TW_width

    def _calculate_orders_due(self):
        orders_due_30 = 0
        orders_due_60 = 0
        orders_due_90 = 0
        orders_due_120 = 0
        orders_due_150 = 0
        orders_due_180 = 0
        orders_due_210 = 0
        orders_due_240 = 0
        orders_due_270 = 0
        EPSILON = 1e-5
        for driver in self.state.drivers.values():
            route = self.state.route_plan[driver.id]
            for stop in route.stops:
                if stop.type == "Delivery":
                    if stop.order.time_window.end - self.state.time <= 0.5 + EPSILON:
                        orders_due_30 += 1
                    elif 0.5 + EPSILON < stop.order.time_window.end - self.state.time <= 1 + EPSILON:
                        orders_due_60 += 1
                    elif 1 + EPSILON < stop.order.time_window.end - self.state.time <= 1.5 + EPSILON:
                        orders_due_90 += 1
                    elif 1.5 + EPSILON < stop.order.time_window.end - self.state.time <= 2 + EPSILON:
                        orders_due_120 += 1
                    elif 2 + EPSILON < stop.order.time_window.end - self.state.time <= 2.5 + EPSILON:
                        orders_due_150 += 1
                    elif 2.5 + EPSILON < stop.order.time_window.end - self.state.time <= 3 + EPSILON:
                        orders_due_180 += 1
                    elif 3 + EPSILON < stop.order.time_window.end - self.state.time <= 3.5 + EPSILON:
                        orders_due_210 += 1
                    elif 3.5 + EPSILON < stop.order.time_window.end - self.state.time <= 4 + EPSILON:
                        #print("TW end", stop.order.time_window.end, "Time", self.state.time, "Width", stop.order.time_window.end - self.state.time)
                        orders_due_240 += 1
                            
                    elif 4 + EPSILON < stop.order.time_window.end - self.state.time <= 4.5 + EPSILON:
                        orders_due_270 += 1
            

                    
                    elif stop.order.time_window.end - self.state.time > 4.5 + EPSILON:
                        print("Nos pasamos socio", stop.order.time_window.end - self.state.time)
                

        return orders_due_30, orders_due_60, orders_due_90, orders_due_120, orders_due_150, orders_due_180, orders_due_210, orders_due_240, orders_due_270

    def _calculate_ratio_of_number_of_picked_order_per_vehicle(self):
        ratio_list = []
        inactive_vehicles = 0
        for driver in self.state.drivers.values():
            route = self.state.route_plan[driver.id]
            total_orders = sum(1 for stop in route.stops if stop.type == "Delivery")
            picked_orders = len(driver.loaded_orders)
            if total_orders > 0 and picked_orders >0:
                ratio = total_orders /picked_orders
            elif total_orders > 0 and picked_orders == 0:
                ratio = total_orders
            else:
                ratio = 0
                inactive_vehicles += 1
            ratio_list.append(ratio)

        return np.mean(ratio_list) if ratio_list else 0.0, inactive_vehicles
    
    def _calculate_cuadrant_locations(self):
        client_locations_1 = 0
        client_locations_2 = 0
        client_locations_3 = 0
        client_locations_4 = 0

        driver_locations_1 = 0
        driver_locations_2 = 0
        driver_locations_3 = 0
        driver_locations_4 = 0
        for driver in self.state.drivers.values():
            if driver.address.location.x >= 0 and driver.address.location.y >= 0:
                driver_locations_1 += 1
            elif driver.address.location.x < 0 and driver.address.location.y >= 0:
                driver_locations_2 += 1
            elif driver.address.location.x < 0 and driver.address.location.y < 0:
                driver_locations_3 += 1
            elif driver.address.location.x >= 0 and driver.address.location.y < 0:
                driver_locations_4 += 1
            route = self.state.route_plan[driver.id]
            for stop in route.stops:
                if stop.type == "Delivery":
                    if stop.order.home.location.x > 0 and stop.order.home.location.y > 0:
                        client_locations_1 += 1
                    elif stop.order.home.location.x < 0 and stop.order.home.location.y > 0:
                        client_locations_2 += 1
                    elif stop.order.home.location.x < 0 and stop.order.home.location.y < 0:
                        client_locations_3 += 1
                    elif stop.order.home.location.x > 0 and stop.order.home.location.y < 0:
                        client_locations_4 += 1

        return client_locations_1, client_locations_2, client_locations_3, client_locations_4, driver_locations_1, driver_locations_2, driver_locations_3, driver_locations_4
    

    def _fourier_expand(self, feat_names, feat_values):

        scales = {
            "Time until cutoff": 16,
           "cont_clientes": 11,
           "cont_clientes * time_until_cutoff" : 126.8,
            "Free time": 10.2,
           "Number of drivers": 9,
           "number_of_drivers * time_until_cutoff": 112,
           "number_of_drivers * time_until_cutoff * cont_clientes": 752,
            "Total slack time": 3.6,
            "Total time window width": 7.4,
            "Standard deviation time window width": 0.75                           # std de TWs
        }

        K = 5     # armónicos por feature (k=1..K)
        include_bias = False
        include_original = True  # útil al principio
        """
        Retorna: [bias?, originales?, sin(2πk z_i), cos(2πk z_i) ...]
        donde z_i = x_i / scale_i
        """

        if K is None:
            K = self.FOURIER_K

        out = []
        if include_bias:
            out.append(1.0)

        if include_original:
            out.extend(feat_values)

        for name, x in zip(feat_names, feat_values):
            s = float(scales.get(name, 1.0))
            if not np.isfinite(x):    # robustez por si llega inf/NaN
                x = 0.0
            if s <= 0.0:
                s = 1.0
            z = x / s  # normalización a “ciclos” del periodo elegido

            # Armónicos deterministas
            for k in range(1, K + 1):
                angle = 2.0 * np.pi * k * z
                out.append(np.sin(angle))
                out.append(np.cos(angle))
        return out

    def _get_dummy_time(self):
        t = self.state.time
        # Índice de la “caja” de una hora: 0..15 (clamp para que t=16 caiga en la última)
        idx = min(int(t), 15)

        v = [0] * 16
        v[idx] = 1
        return tuple(v)
    

    def _real_slack(self):
        slack_severity = []
        for driver in self.state.drivers.values():
            route = self.state.route_plan[driver.id]
            route_slack = [100]*len(route.stops)
            if route.departure_time != float('inf'): 
                i = 0
                for stop in route.stops:
                    if stop.type == "Delivery":
                        route_slack[i] = stop.order.time_window.end - stop.arrival_time
                    
                    i += 1
                
                #driver_slack = driver.logout_time - stop.arrival_time

                #route_slack.append(driver_slack)
                idx_min, val_min = min(enumerate(route_slack), key=lambda t: t[1])
            
                number_of_clients_affected_by_min_slack = idx_min + 1
                slack_severity.append(number_of_clients_affected_by_min_slack * (val_min))
        
        #mean_slack_severity = np.mean(slack_severity) if slack_severity else 0.0
        #std_slack_severity = np.std(slack_severity) if slack_severity else 0.0
        sum_slack_severity = np.sum(slack_severity) if slack_severity else 0.0
        return sum_slack_severity



    def _calculate_driver_logged_in_time(self):
        total_logged_in_time = []
        for driver in self.state.drivers.values():
            total_logged_in_time.append(self.state.time - driver.login_time)

        return np.mean(total_logged_in_time) if total_logged_in_time else 0.0 , total_logged_in_time

    @staticmethod
    def _calculate_slack_times_driver_login(slack_list, login_list):
        total_slack_60 = 0.0
        slack_times_login_60 = 0.0
        total_slack_120 = 0.0
        slack_times_login_120 = 0.0
        total_slack_180 = 0.0
        slack_times_login_180 = 0.0
        total_slack_240 = 0.0
        slack_times_login_240 = 0.0
        if not slack_list or not login_list:
            return total_slack_60, total_slack_120, total_slack_180, total_slack_240, slack_times_login_60, slack_times_login_120, slack_times_login_180, slack_times_login_240
        
        for idx, login_time in enumerate(login_list):
            if 0 < login_time <= 1:
                total_slack_60 += slack_list[idx]
                slack_times_login_60 += slack_list[idx] * login_time
            elif 1 < login_time <= 2:
                total_slack_120 += slack_list[idx]
                slack_times_login_120 += slack_list[idx] * login_time
            elif 2 < login_time <= 3:
                total_slack_180 += slack_list[idx]
                slack_times_login_180 += slack_list[idx] * login_time
            else:
                total_slack_240 += slack_list[idx]
                slack_times_login_240 += slack_list[idx] * login_time

        return total_slack_60, total_slack_120, total_slack_180, total_slack_240, slack_times_login_60, slack_times_login_120, slack_times_login_180, slack_times_login_240

    def _calculate_slack_times_driver_login_2(self, slack_list, login_list):
        #Queremos simplemente los últimos dos slack times login.
        total_slack_times_login_second_to_last_position = 0.0
        total_slack_times_login_last_position = 0.0

        if not slack_list or not login_list:
            return total_slack_times_login_second_to_last_position, total_slack_times_login_last_position
        
        max_driver_connection_time = self.state.get_driver_max_connection_time()
        
        for idx, login_time in enumerate(login_list):
            if max_driver_connection_time - 2 < login_time <= max_driver_connection_time - 1:
                total_slack_times_login_second_to_last_position += slack_list[idx] * login_time
            
            elif max_driver_connection_time - 1 < login_time:
                #print(max_driver_connection_time - login_time)
                total_slack_times_login_last_position += slack_list[idx] * login_time

        return total_slack_times_login_second_to_last_position, total_slack_times_login_last_position


    def _calculate_driver_login_time_for_insertion(self):
        if self.state.vehicle_inserted is None:
            return 0.0
        driver_id = self.state.vehicle_inserted
        driver = self.state.drivers[driver_id]
        login_time = self.state.time - driver.login_time
        return login_time

    def _calculate_insertion_tw_width(self):
        if self.state.TW_Inserted is None:
            return 0.0
        return self.state.TW_Inserted.end - self.state.TW_Inserted.beginning