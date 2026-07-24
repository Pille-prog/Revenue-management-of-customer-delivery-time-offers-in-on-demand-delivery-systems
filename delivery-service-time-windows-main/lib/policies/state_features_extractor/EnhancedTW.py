from .base import StateFeaturesExtractor
from lib.state.state import State
from typing import List, Tuple, Dict
from lib.entities.driver import Driver
from lib.entities.order import Order
import numpy as np
from scipy.spatial import ConvexHull, QhullError

REQUESTS_CUTOFF_TIME = 8
EPSILON = 1e-6

class StateFeaturesExtractor_EnhancedTW(StateFeaturesExtractor):
    """
    Enhanced state features extractor for delivery service time windows optimization.

    This extractor combines the proven effective features (time_until_cutoff, total_slack,
    total_clients, total_TW_width) with additional features that better capture the
    stochastic nature of driver availability, demand dynamics, and system resource utilization.

    Key improvements:
    1. Resource utilization and capacity features
    2. Temporal urgency and demand pressure indicators
    3. Driver availability and stability metrics
    4. Route efficiency and workload distribution
    5. System state uncertainty quantification
    """

    def extract(self, state: State) -> List[float]:
        self._set_state(state)

        # Core proven features
        time_until_cutoff = self._get_time_until_cutoff()
        mean_slack, std_slack, total_slack, _, slack_list, total_clients = self.mean_var_travel_time_per_route()
        mean_total_TW_width, std_TW_width, total_TW_width = self._calculate_mean_TW_width()

        # Enhanced features for better VFA learning
        # 1. Resource Utilization Features
        available_drivers, total_drivers, avg_remaining_session_time = self._calculate_driver_availability_metrics()
        driver_utilization_rate = self._calculate_driver_utilization_rate()

        # 2. Temporal Urgency Features
        urgent_orders_ratio = self._calculate_urgent_orders_ratio()
        demand_density = total_clients / (time_until_cutoff + EPSILON)
        slack_per_remaining_time = total_slack / (time_until_cutoff + EPSILON)

        # 3. Workload Distribution Features
        workload_imbalance = self._calculate_workload_imbalance()
        #avg_route_progress = self._calculate_average_route_progress()

        # 4. System Stability Features
        #driver_session_variability = self._calculate_driver_session_variability()
        #capacity_trend = self._calculate_capacity_trend()

        # 5. Spatial Efficiency Features
        #spatial_efficiency = self._calculate_spatial_efficiency()

        # 6. Forward-looking Features
        #capacity_pressure = self._calculate_capacity_pressure()
        #bottleneck_severity = self._calculate_bottleneck_severity()

        return [
            # Core proven features (keep these!)
            time_until_cutoff,
            total_slack,
            total_clients,
            total_TW_width,

            # Enhanced resource utilization features
            available_drivers,
            driver_utilization_rate,
            #avg_remaining_session_time,

            # Temporal urgency features
            urgent_orders_ratio,
            demand_density,
            slack_per_remaining_time,

            # Workload distribution features
            workload_imbalance,
            #avg_route_progress,

            # System stability features
            #driver_session_variability,
            #capacity_trend,

            # Efficiency features
            #spatial_efficiency,

            # Forward-looking features
            #capacity_pressure,
            #bottleneck_severity
        ]

    @property
    def features(self) -> List[str]:
        return [
            # Core proven features
            "time_until_cutoff",
            "total_slack",
            "total_clients",
            "total_TW_width",

            # Enhanced resource utilization features
            "available_drivers",
            "driver_utilization_rate",
            #"avg_remaining_session_time",

            # Temporal urgency features
            "urgent_orders_ratio",
            "demand_density",
            "slack_per_remaining_time",

            # Workload distribution features
            "workload_imbalance",
            #"avg_route_progress",

            # System stability features
            #"driver_session_variability",
            #"capacity_trend",

            # Efficiency features
            #"spatial_efficiency",

            # Forward-looking features
            #capacity_pressure,
            #"bottleneck_severity"
        ]

    def _set_state(self, state: State):
        self.state = state

    def _get_time_until_cutoff(self) -> float:
        return max(0.0, REQUESTS_CUTOFF_TIME - self.state.time)

    def mean_var_travel_time_per_route(self):
        """Reuse logic from HardTW.py for total_slack and total_clients calculation"""
        travel_time_list = []
        slack_list = []
        total_clients = 0

        for driver in self.state.drivers.values():
            route = self.state.route_plan[driver.id]
            last_dep = route.departure_time

            if last_dep != float('inf'):
                travel_time_per_route = 0
                slack_per_route = 0

                for stop in route.stops:
                    if last_dep == float('inf'):
                        break

                    travel_time_per_route += max(0.0, stop.arrival_time - last_dep)
                    last_dep = stop.departure_time

                    if stop.type == "Delivery":
                        slack = stop.order.time_window.end - stop.arrival_time
                        slack_per_route += slack
                        total_clients += 1

                travel_time_list.append(travel_time_per_route)
                slack_list.append(slack_per_route)

        mean_slack = np.mean(slack_list) if slack_list else 0.0
        std_slack = np.std(slack_list) if slack_list else 0.0
        total_slack = np.sum(slack_list) if slack_list else 0.0

        return mean_slack, std_slack, total_slack, 0.0, slack_list, total_clients

    def _calculate_mean_TW_width(self):
        """Reuse logic from HardTW.py for TW width calculation"""
        TW_width_list = []

        for driver in self.state.drivers.values():
            route = self.state.route_plan[driver.id]
            for stop in route.stops:
                if stop.type == "Delivery":
                    time_window_width = stop.order.time_window.end - max(
                        stop.order.time_window.beginning, self.state.time
                    )
                    TW_width_list.append(time_window_width)

        mean_total_TW_width = np.mean(TW_width_list) if TW_width_list else 0.0
        std_TW_width = np.std(TW_width_list) if TW_width_list else 0.0
        total_TW_width = np.sum(TW_width_list) if TW_width_list else 0.0

        return mean_total_TW_width, std_TW_width, total_TW_width

    def _calculate_driver_availability_metrics(self) -> Tuple[float, float, float]:
        """Calculate driver availability and session time metrics"""
        active_drivers = []
        remaining_session_times = []

        for driver in self.state.drivers.values():
            if driver.readiness_time <= self.state.time < driver.logout_time:
                active_drivers.append(driver)
                remaining_time = max(0.0, driver.logout_time - self.state.time)
                remaining_session_times.append(remaining_time)

        available_drivers = len(active_drivers)
        total_drivers = len(self.state.drivers)
        avg_remaining_session_time = np.mean(remaining_session_times) if remaining_session_times else 0.0

        return float(available_drivers), float(total_drivers), avg_remaining_session_time

    def _calculate_driver_utilization_rate(self) -> float:
        """Calculate the proportion of drivers that are currently busy"""
        if not self.state.drivers:
            return 0.0

        busy_drivers = 0
        active_drivers = 0

        for driver in self.state.drivers.values():
            if driver.readiness_time <= self.state.time < driver.logout_time:
                active_drivers += 1
                route = self.state.route_plan[driver.id]
                if route.departure_time != float('inf') and len(route.stops) > 0:
                    busy_drivers += 1

        return busy_drivers / max(1, active_drivers)

    def _calculate_urgent_orders_ratio(self) -> float:
        """Calculate ratio of orders due within 30 minutes"""
        urgent_orders = 0
        total_orders = 0

        for driver in self.state.drivers.values():
            route = self.state.route_plan[driver.id]
            for stop in route.stops:
                if stop.type == "Delivery":
                    total_orders += 1
                    time_until_due = stop.order.time_window.end - self.state.time
                    if time_until_due <= 0.5:  # 30 minutes
                        urgent_orders += 1

        return urgent_orders / max(1, total_orders)

    def _calculate_workload_imbalance(self) -> float:
        """Calculate workload imbalance across drivers"""
        workloads = []

        for driver in self.state.drivers.values():
            if driver.readiness_time <= self.state.time < driver.logout_time:
                route = self.state.route_plan[driver.id]
                workload = len([stop for stop in route.stops if stop.type == "Delivery"])
                workloads.append(workload)

        if len(workloads) < 2:
            return 0.0

        return max(workloads) - min(workloads)

    def _calculate_average_route_progress(self) -> float:
        """Calculate average progress through routes"""
        progress_values = []

        for driver in self.state.drivers.values():
            route = self.state.route_plan[driver.id]
            if route.departure_time != float('inf') and len(route.stops) > 0:
                completed_stops = 0
                for stop in route.stops:
                    if stop.arrival_time <= self.state.time:
                        completed_stops += 1
                    else:
                        break

                progress = completed_stops / len(route.stops)
                progress_values.append(progress)

        return np.mean(progress_values) if progress_values else 0.0

    def _calculate_driver_session_variability(self) -> float:
        """Calculate variability in remaining driver session times"""
        remaining_times = []

        for driver in self.state.drivers.values():
            if driver.readiness_time <= self.state.time < driver.logout_time:
                remaining_time = driver.logout_time - self.state.time
                remaining_times.append(remaining_time)

        return np.std(remaining_times) if len(remaining_times) > 1 else 0.0

    def _calculate_capacity_trend(self) -> float:
        """Estimate capacity trend based on upcoming driver logouts"""
        current_capacity = 0
        future_capacity = 0  # capacity in 1 hour

        for driver in self.state.drivers.values():
            # Current capacity
            if driver.readiness_time <= self.state.time < driver.logout_time:
                current_capacity += 1

            # Future capacity (1 hour from now)
            future_time = self.state.time + 1.0
            if driver.readiness_time <= future_time < driver.logout_time:
                future_capacity += 1

        return future_capacity - current_capacity

    def _calculate_spatial_efficiency(self) -> float:
        """Calculate spatial efficiency using route compactness"""
        total_distances = []
        hull_areas = []

        for driver in self.state.drivers.values():
            route = self.state.route_plan[driver.id]
            if route.departure_time == float('inf') or len(route.stops) < 3:
                continue

            coordinates = []
            total_distance = 0.0

            prev_location = driver.address.location

            for stop in route.stops:
                if stop.type == "Delivery":
                    location = stop.order.home.location
                    coordinates.append([location.x, location.y])

                    # Calculate distance
                    distance = np.sqrt((location.x - prev_location.x)**2 +
                                     (location.y - prev_location.y)**2)
                    total_distance += distance
                    prev_location = location

            if len(coordinates) >= 3:
                try:
                    coordinates = np.array(coordinates)
                    coordinates = np.unique(coordinates, axis=0)

                    if len(coordinates) >= 3:
                        hull = ConvexHull(coordinates)
                        area = hull.volume  # In 2D, volume = area

                        if area > 0:
                            compactness = total_distance / area
                            total_distances.append(compactness)
                except QhullError:
                    continue

        return np.mean(total_distances) if total_distances else 0.0

    def _calculate_capacity_pressure(self) -> float:
        """Calculate pressure on system capacity"""
        time_remaining = self._get_time_until_cutoff()
        if time_remaining <= 0:
            return float('inf')

        # Count unassigned orders that need immediate attention
        unassigned_orders = [order for order in self.state.orders.values()
                           if not order.is_assigned]

        # Count available driver capacity
        available_capacity = 0
        for driver in self.state.drivers.values():
            if driver.readiness_time <= self.state.time < driver.logout_time:
                remaining_time = driver.logout_time - self.state.time
                # Rough estimate: each driver can handle ~3 orders per hour
                capacity = max(0, remaining_time * 3)
                available_capacity += capacity

        demand = len(unassigned_orders)

        return demand / max(available_capacity, EPSILON)

    def _calculate_bottleneck_severity(self) -> float:
        """Calculate severity of routing bottlenecks"""
        max_travel_times = []

        for driver in self.state.drivers.values():
            if driver.readiness_time <= self.state.time < driver.logout_time:
                route = self.state.route_plan[driver.id]

                # Find maximum travel time in route
                max_travel = 0.0
                prev_time = route.departure_time if route.departure_time != float('inf') else self.state.time

                for stop in route.stops:
                    if prev_time != float('inf'):
                        travel_time = max(0.0, stop.arrival_time - prev_time)
                        max_travel = max(max_travel, travel_time)
                        prev_time = stop.departure_time

                max_travel_times.append(max_travel)

        return np.max(max_travel_times) if max_travel_times else 0.0