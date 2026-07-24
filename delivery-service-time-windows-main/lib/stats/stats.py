from typing import List, Type, TypeVar
from collections import defaultdict
from .events import (
    DelayPenaltyEvent,
    DeliveryDelayEvent,
    DriverLoginEvent,
    DriverLogoutEvent,
    DriverMovementEvent,
    RejectionPenaltyEvent,
    RequestArrivalEvent,
    RequestAssignmentEvent,
    TimeWindowAcceptanceEvent,
    TimeWindowOfferEvent,
    ResponseTimeEvent,
    DriverPickupEvent,
    DriverDeliveryEvent,
    NonOfferedTimeWindowEventDueToNoDrivers,
    NoneOfferedDueToLargeCost,
    NonOfferedTimeWindowEventDueOtherReasons
)
from statistics import mean, stdev


T = TypeVar('T')


REQUESTS_CUTOFF_TIME = 16.0

#En resumen, Stats es tu “contenedor de estadísticas”: registra cada evento relevante, y al
# final te da un conjunto ordenado de métricas y KPI’s para evaluar el desempeño de tu política.

class Stats:
    def __init__(self):
        self.events = []


    def kpis_to_json(self):
        self._calculate_kpis()

        return {
            kpi: round(value, 3)
            for kpi, value in self.kpis.items()
        }


    def restart(self):
        self.events = []
        self.statistics = {}
        self.kpis = {}


    def _calculate_kpis(self):
        self._calculate_statistics()

        self.kpis = {}

        self._calculate_cost_per_request_kpis()
        self._calculate_fraction_of_accepted_requests_kpi()
        self._calculate_fraction_of_on_time_deliveries_kpi()
        #self._calculate_delay_per_accepted_request_kpi()
        #self._calculate_delay_per_late_delivery_kpi()
        #self._calculate_delay_standard_deviation()
        self._calculate_max_delay()
        self._calculate_occupation_kpi()
        self._calculate_routing_time_per_accepted_request_kpi()
        #self._calculate_fraction_of_postponements_kpi()
        self._calculate_average_time_window_offered_kpi()
        self._calculate_average_time_window_accepted_kpi()
        self._calculate_average_time_window_offered_when_action_is_assignment_kpi()
        #############################################
        self._calculate_fraction_of_non_offered_TW()
        self._calculate_fraction_of_accepted_requests_of_offered_TW_kpi()
        ################################################
        #self._calculate_average_time_window_offered_when_action_is_postponement_kpi()
        #self._calculate_average_time_postponed_requests_remain_unassigned()
        self._calculate_average_amount_of_carried_requests()
        self._calculate_max_amount_of_carried_requests()
        self._calculate_average_amount_of_served_requests()
        self._calculate_amount_of_served_requests_standard_deviation()
        self._calculate_average_response_time()
        self._calculate_non_offered_TW()



    def _calculate_cost_per_request_kpis(self):
        rejection_cost = self.statistics["Rejection cost"]
        delay_cost = self.statistics["Delay cost"]
        
        #total_travel_hours = sum(
        #    sum(hours_list)
        #    for hours_list in self.statistics["Driver movements"].values()
        #        )
        #travel_cost = total_travel_hours
        
        hours_of_travel = 0
        for driver_id, travel_hours in self.statistics["Driver movements"].items():
            if driver_id not in self.statistics["Driver logins"]:
                continue

            hours_of_travel += sum(travel_hours)
        
        travel_cost = hours_of_travel
        
        travel_cost = 0
        cost = rejection_cost + delay_cost + travel_cost

        num_requests = len(self.statistics["Request arrivals"])

        try:
            self.kpis["Cost"] = cost
            self.kpis["Travel time cost"] = travel_cost
            self.kpis["Rejection cost"] = rejection_cost
            self.kpis["Delay cost"] = delay_cost
            self.kpis["Cost per request"] = cost / num_requests
            self.kpis["Rejection cost per request"] = rejection_cost / num_requests
            self.kpis["Delay cost per request"] = delay_cost / num_requests
            self.kpis["Travel time cost per request"]   = travel_cost / num_requests
        except ZeroDivisionError:
            return


    def _calculate_fraction_of_accepted_requests_kpi(self):
        num_acceptances = len(self.statistics["Time window acceptances"])
        num_arrivals = len(self.statistics["Request arrivals"])

        try:
            self.kpis["Fraction of accepted requests"] = num_acceptances / num_arrivals
        except ZeroDivisionError:
            return
    
    def _calculate_fraction_of_non_offered_TW(self):
        num_arrivals = len(self.statistics["Request arrivals"])
        num_tw_offers = len(self.statistics["Time window offers"])
        #print((num_arrivals - num_tw_offers) / num_arrivals)

        try:
            self.kpis["Fraction of non-offered time windows"] = (num_arrivals - num_tw_offers) / num_arrivals
        except ZeroDivisionError:
            return
    
    def _calculate_fraction_of_accepted_requests_of_offered_TW_kpi(self):
        num_acceptances = len(self.statistics["Time window acceptances"])
        num_tw_offers = len(self.statistics["Time window offers"])
        #print(self.statistics["Time window offers"])

        try:
            self.kpis["Fraction of accepted requests of offered time windows"] = num_acceptances / num_tw_offers
        except ZeroDivisionError:
            return

    def _calculate_fraction_of_on_time_deliveries_kpi(self):
        num_deliveries = len(self.statistics["Delivery delays"])
        num_on_time_deliveries = len([
            1 for delay in self.statistics["Delivery delays"].values()
            if delay <= 0
        ])

        try:
            self.kpis["Fraction of on time deliveries"] = num_on_time_deliveries / num_deliveries
        except ZeroDivisionError:
            return


    def _calculate_delay_per_accepted_request_kpi(self):
        num_accepted_requests = len(self.statistics["Time window acceptances"])
        total_delay = sum(self.statistics["Delivery delays"].values())

        try:
            self.kpis["Delay per accepted request"] = total_delay / num_accepted_requests
        except ZeroDivisionError:
            return


    def _calculate_delay_per_late_delivery_kpi(self):
        late_delivery_delays = [
            delay for delay in self.statistics["Delivery delays"].values()
            if delay > 0
        ]
        num_late_deliveries = len(late_delivery_delays)
        total_delay = sum(late_delivery_delays)

        try:
            self.kpis["Delay per late delivery"] = total_delay / num_late_deliveries
        except ZeroDivisionError:
            self.kpis["Delay per late delivery"] = 0.0


    def _calculate_max_delay(self):
        late_delivery_delays = [
            delay for delay in self.statistics["Delivery delays"].values()
            if delay > 0
        ]

        if not late_delivery_delays:
            self.kpis["Max delay"] = 0
        else:
            self.kpis["Max delay"] = max(late_delivery_delays)


    def _calculate_delay_standard_deviation(self):
        late_delivery_delays = [
            delay for delay in self.statistics["Delivery delays"].values()
            if delay > 0
        ]

        if len(late_delivery_delays) < 2:
            self.kpis["Delivery delays standard deviation"] = 0
        else:
            self.kpis["Delivery delays standard deviation"] = stdev(late_delivery_delays)


    def _calculate_occupation_kpi(self):
        man_hours = 0
        for driver_id, login_time in self.statistics["Driver logins"].items():
            logout_time = self.statistics["Driver logouts"][driver_id]
            man_hours += logout_time - login_time

        hours_of_travel = 0
        for travel_hours in self.statistics["Driver movements"].values():
            hours_of_travel += sum(travel_hours)

        try:
            self.kpis["Occupation"] = hours_of_travel / man_hours
        except ZeroDivisionError:
            return


    def _calculate_routing_time_per_accepted_request_kpi(self):
        hours_of_travel = 0
        for driver_id, travel_hours in self.statistics["Driver movements"].items():
            if driver_id not in self.statistics["Driver logins"]:
                continue

            hours_of_travel += sum(travel_hours)

        num_accepted_requests = len(self.statistics["Time window acceptances"])

        try:
            routing_time_per_accepted_request = hours_of_travel / num_accepted_requests
            self.kpis["Routing time per accepted request"] = routing_time_per_accepted_request
        except ZeroDivisionError:
            return


    def _calculate_fraction_of_postponements_kpi(self):
        postponements = [
            1 for [_, is_assignment] in self.statistics["Time window acceptances"].values()
            if not is_assignment
        ]

        try:
            fraction_of_postponements = len(postponements) /\
                len(self.statistics["Time window acceptances"])
            self.kpis["Fraction of postponements"] = \
                fraction_of_postponements
        except ZeroDivisionError:
            return


    def _calculate_average_time_window_offered_kpi(self):
        num_offers = len(self.statistics["Time window offers"])
        summed_offers = sum(self.statistics["Time window offers"].values())
        #print("Average time window offered", summed_offers / num_offers)
        #print(self.statistics["Time window offers"])
        #print(self.statistics["Time window offers"])

        try:
            self.kpis["Average time window offered"] = summed_offers / num_offers
        except ZeroDivisionError:
            return


    def _calculate_average_time_window_accepted_kpi(self):
        accepted_offers = [
            self.statistics["Time window offers"][request_id]
            for request_id in self.statistics["Time window acceptances"]
        ]

        try:
            self.kpis["Average time window accepted"] = sum(accepted_offers) /\
                len(accepted_offers)
        except ZeroDivisionError:
            return


    def _calculate_average_time_window_offered_when_action_is_assignment_kpi(self):
        accepted_offers_when_action_is_assignment = [
            self.statistics["Time window offers"][request_id]
            for request_id, [_, is_assignment] in self.statistics["Time window acceptances"].items()
            if is_assignment
        ]

        try:
            self.kpis["Average assignment time window offered"] = \
                sum(accepted_offers_when_action_is_assignment) /\
                len(accepted_offers_when_action_is_assignment)
        except ZeroDivisionError:
            return


    def _calculate_average_time_window_offered_when_action_is_postponement_kpi(self):
        accepted_offers_when_action_is_postponement = [
            self.statistics["Time window offers"][request_id]
            for request_id, [_, is_assignment] in self.statistics["Time window acceptances"].items()
            if not is_assignment
        ]

        try:
            self.kpis["Average postponement time window offered"] = \
                sum(accepted_offers_when_action_is_postponement) /\
                len(accepted_offers_when_action_is_postponement)
        except ZeroDivisionError:
            return


    def _calculate_average_time_postponed_requests_remain_unassigned(self):
        time_request_remains_unassigned = []

        for request_id, [arrival_time, is_assignment] \
        in self.statistics["Time window acceptances"].items():
            if is_assignment:
                continue

            try:
                assignment_time = self.statistics["Request assignments"][request_id]
                time_request_remains_unassigned.append(assignment_time - arrival_time)
            except KeyError:
                pass

        try:
            self.kpis["Average time postponed requests remain unassigned"] = \
                sum(time_request_remains_unassigned) /\
                len(time_request_remains_unassigned)
        except ZeroDivisionError:
            return


    def _calculate_average_amount_of_carried_requests(self):
        requests_loaded_in_time = self.statistics["Loaded requests"]

        loaded_requests_per_driver = defaultdict(float)

        for driver_id, loaded_request_pairs in requests_loaded_in_time.items():
            if loaded_request_pairs[0] is loaded_request_pairs[-1]:
                continue

            login_time, _ = loaded_request_pairs[0]
            logout_time, _ = loaded_request_pairs[-1]
            connection_time = logout_time - login_time

            last_event_time = 0.0
            last_loaded_requests = 0.0

            for time, load in loaded_request_pairs:
                loaded_requests_per_driver[driver_id] += \
                    (time - last_event_time) * last_loaded_requests / connection_time

                last_event_time = time
                last_loaded_requests = load

        try:
            self.kpis["Average amount of loaded requests"] = \
                sum(loaded_requests_per_driver.values()) / len(loaded_requests_per_driver)
        except ZeroDivisionError:
            pass


    def _calculate_max_amount_of_carried_requests(self):
        requests_loaded_in_time = self.statistics["Loaded requests"]

        max_carried_requests = []

        for loaded_request_pairs in requests_loaded_in_time.values():
            max_carried_requests.append(
                max(load for _, load in loaded_request_pairs)
            )

        self.kpis["Max amount of loaded requests"] = max(max_carried_requests)


    def _calculate_average_amount_of_served_requests(self):
        served_requests = self.statistics["Served requests"]

        if len(served_requests) == 0:
            self.kpis["Average served requests per driver"] = 0
        else:
            average_served_requests = mean(served_requests.values())
            self.kpis["Average served requests per driver"] = average_served_requests


    def _calculate_amount_of_served_requests_standard_deviation(self):
        served_requests = self.statistics["Served requests"]

        if len(served_requests) < 2:
            self.kpis["Served requests per driver standard deviation"] = 0.0

        else:
            self.kpis["Served requests per driver standard deviation"] = stdev(
                served_requests.values()
            )


    def _calculate_average_response_time(self):
        response_times = self.statistics["Response times"]

        self.kpis["Response time"] = sum(response_times) / len(response_times)


    def _calculate_statistics(self):
        self.statistics = {}

        self._calculate_rejection_cost()
        self._calculate_delay_cost()

        self._build_request_arrivals_dict()

        self._build_delivery_delays_dict()

        self._build_driver_logins_dict()
        self._build_driver_logouts_dict()
        self._build_driver_movements_dict()

        self._build_time_window_offers_dict()
        self._build_time_window_acceptances_dict()

        self._build_request_assignments_dict()

        self._build_loaded_requests_dict()

        self._build_served_requests_dict()

        self._build_response_times_dict()


    def _calculate_rejection_cost(self):
        rejection_penalty_events = self._get_filtered_events(RejectionPenaltyEvent)
        rejection_cost = sum([ev.penalty for ev in rejection_penalty_events])
        self.statistics["Rejection cost"] = rejection_cost


    def _get_filtered_events(self, cls: Type[T]) -> List[T]:
        return [ev for ev in self.events if isinstance(ev, cls)]


    def _calculate_delay_cost(self):
        delay_penalty_events = self._get_filtered_events(DelayPenaltyEvent)
        delay_cost = sum([ev.penalty for ev in delay_penalty_events])
        self.statistics["Delay cost"] = delay_cost


    def _build_request_arrivals_dict(self):
        request_arrival_events = self._get_filtered_events(RequestArrivalEvent)
        request_arrivals = {
            ev.request_id: ev.time for ev in request_arrival_events
        }

        self.statistics["Request arrivals"] = request_arrivals


    def _build_delivery_delays_dict(self):
        delivery_delay_events = self._get_filtered_events(DeliveryDelayEvent)
        delays = {
            ev.request_id: ev.hours_of_delay for ev in delivery_delay_events
        }

        self.statistics["Delivery delays"] = delays


    def _build_driver_logins_dict(self):
        driver_login_events = self._get_filtered_events(DriverLoginEvent)
        logins = {ev.driver_id: ev.time for ev in driver_login_events}

        self.statistics["Driver logins"] = logins


    def _build_driver_logouts_dict(self):
        driver_logout_events = self._get_filtered_events(DriverLogoutEvent)
        logouts = {ev.driver_id: ev.time for ev in driver_logout_events}

        self.statistics["Driver logouts"] = logouts


    def _build_driver_movements_dict(self):
        driver_movement_events = self._get_filtered_events(DriverMovementEvent)

        movements = defaultdict(list)
        for ev in driver_movement_events:
            movements[ev.driver_id].append(ev.hours_of_travel)

        self.statistics["Driver movements"] = movements


    def _build_time_window_offers_dict(self):
        time_window_offer_events = self._get_filtered_events(TimeWindowOfferEvent)
        time_window_offers = {
            ev.request_id: ev.hours for ev in time_window_offer_events
        }
        self.statistics["Time window offers"] = time_window_offers


    def _build_time_window_acceptances_dict(self):
        time_window_acceptance_events = self._get_filtered_events(
            TimeWindowAcceptanceEvent
        )
        time_window_acceptances = {
            ev.request_id: [ev.time, ev.is_assignment]
            for ev in time_window_acceptance_events
        }
        self.statistics["Time window acceptances"] = time_window_acceptances
        #print(self.statistics["Time window acceptances"])


    def _build_request_assignments_dict(self):
        request_assignment_events = self._get_filtered_events(
            RequestAssignmentEvent
        )
        request_assignments = {
            ev.request_id: ev.time for ev in request_assignment_events
        }

        self.statistics["Request assignments"] = request_assignments


    def _build_served_requests_dict(self):
        pickup_events = [
            event for event in self._get_filtered_events(DriverPickupEvent)
            if event.time < REQUESTS_CUTOFF_TIME
        ]

        served_requests = defaultdict(int)
        for event in pickup_events:
            served_requests[event.driver_id] += 1

        self.statistics["Served requests"] = served_requests


    def _build_loaded_requests_dict(self):
        login_events = self._get_filtered_events(DriverLoginEvent)
        logout_events = self._get_filtered_events(DriverLogoutEvent)
        pickup_events = self._get_filtered_events(DriverPickupEvent)
        delivery_events = self._get_filtered_events(DriverDeliveryEvent)

        events = sorted(
            login_events + logout_events + pickup_events + delivery_events,
            key=lambda ev: ev.time
        )

        loaded_requests = defaultdict(int)
        requests_loaded_in_time = defaultdict(list)

        for event in events:
            if isinstance(event, DriverLoginEvent) or isinstance(event, DriverLogoutEvent):
                requests_loaded_in_time[event.driver_id].append([event.time, 0])
            else:
                if isinstance(event, DriverPickupEvent):
                    loaded_requests[event.driver_id] += 1
                else:
                    loaded_requests[event.driver_id] -= 1

                requests_loaded_in_time[event.driver_id].append(
                    [event.time, loaded_requests[event.driver_id]]
                )

        self.statistics["Loaded requests"] = requests_loaded_in_time


    def _build_response_times_dict(self):
        response_time_events = self._get_filtered_events(ResponseTimeEvent)
        response_times = [ev.response_time for ev in response_time_events]

        self.statistics["Response times"] = response_times

    """
    ----------------------------------------------------------------------------
    """


    def register_driver_login(self, time: float, driver_id: int):
        event = DriverLoginEvent(time, driver_id)
        self.events.append(event)


    def register_driver_logout(self, time: float, driver_id: int):
        event = DriverLogoutEvent(time, driver_id)
        self.events.append(event)


    def register_rejection_penalty(self, time: float, penalty: float):
        event = RejectionPenaltyEvent(time, penalty)
        self.events.append(event)


    def register_driver_movement(
        self,
        time: float,
        driver_id: int,
        hours_of_travel: float
    ):
        event = DriverMovementEvent(time, driver_id, hours_of_travel)
        self.events.append(event)


    def register_delay_penalty(self, time: float, penalty: float):
        event = DelayPenaltyEvent(time, penalty)
        self.events.append(event)


    def register_request_arrival(self, time: float, request_id: int):
        event = RequestArrivalEvent(time, request_id)
        self.events.append(event)


    def register_delivery_delay(
        self,
        time: float,
        request_id: int,
        hours_of_delay: float
    ):
        event = DeliveryDelayEvent(time, request_id, hours_of_delay)
        self.events.append(event)


    def register_pickup(self, time: float, driver_id: int):
        event = DriverPickupEvent(time, driver_id)
        self.events.append(event)


    def register_delivery(self, time: float, driver_id: int):
        event = DriverDeliveryEvent(time, driver_id)
        self.events.append(event)


    def register_time_window_offer(
        self,
        time: float,
        request_id: int,
        hours: float,
        response_time: float
    ):
        event = TimeWindowOfferEvent(time, request_id, hours, response_time)
        self.events.append(event)


    def register_time_window_acceptance(
        self,
        time: float,
        request_id: int,
        is_assignment: bool
    ):
        event = TimeWindowAcceptanceEvent(time, request_id, is_assignment)
        self.events.append(event)


    def register_request_assignment(self, time: float, request_id: int):
        event = RequestAssignmentEvent(time, request_id)
        self.events.append(event)


    def register_response_time(self, time: float, response_time: float):
        #Registra el tiempo que se demora en generar la ventana de tiempo.
        event = ResponseTimeEvent(time, response_time)
        self.events.append(event)

    def register_non_offered_time_window_due_to_no_drivers(self, time: float):
        event = NonOfferedTimeWindowEventDueToNoDrivers(time)
        self.events.append(event)

    def register_non_offered_time_window_due_to_other_reasons(self, time: float):
        event = NonOfferedTimeWindowEventDueOtherReasons(time)
        self.events.append(event)

    def register_non_offered_time_window_due_to_large_cost(self, time: float):
        event = NoneOfferedDueToLargeCost(time)
        self.events.append(event)

    def _calculate_non_offered_TW(self):
        none_offered_TW_due_to_drivers = self._get_filtered_events(NonOfferedTimeWindowEventDueToNoDrivers)
        none_offered_TW_due_to_large_cost = self._get_filtered_events(NoneOfferedDueToLargeCost)
        none_offered_TW_due_to_other_reasons = self._get_filtered_events(NonOfferedTimeWindowEventDueOtherReasons)

        number_requests = len(self.statistics["Request arrivals"])

        self.kpis["Fraction of non-offered time windows due to no drivers"] = len(none_offered_TW_due_to_drivers) / number_requests if number_requests > 0 else 0
        self.kpis["Fraction of non-offered time windows due to large cost"] = len(none_offered_TW_due_to_large_cost) / number_requests if number_requests > 0 else 0
        self.kpis["Fraction of non-offered time windows due to other reasons"] = len(none_offered_TW_due_to_other_reasons) / number_requests if number_requests > 0 else 0