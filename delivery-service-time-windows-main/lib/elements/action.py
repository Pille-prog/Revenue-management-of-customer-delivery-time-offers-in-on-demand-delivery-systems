from lib.elements.time_window import TimeWindow
from lib.elements.insertion import Insertion
from lib.route_plan.route_schedule import RouteSchedule


class Action:
    def __init__(
        self,
        immediate_cost: float,
        delay:float,
        travel_time: float,
        expected_cost: float,
        time_window: TimeWindow,
        insertion: Insertion,
    ):
        self.immediate_cost = immediate_cost
        self.expected_cost = expected_cost

        self.time_window = time_window
        self.insertion = insertion

        self.immediate_delay = delay
        self.immediate_travel_time = travel_time



    def __repr__(self):
        return (f"Action[{self.immediate_cost:.2f}, {self.expected_cost:.2f}]"
                f"\n- {self.time_window}\n- {self.insertion}")
