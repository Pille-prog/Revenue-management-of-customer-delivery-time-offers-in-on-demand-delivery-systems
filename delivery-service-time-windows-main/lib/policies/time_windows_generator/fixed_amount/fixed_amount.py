from lib.policies.time_windows_generator.base import TimeWindowsGenerator
from lib.state.state import State
from lib.elements.time_window import TimeWindow
from typing import List


request_cutoff_time = 16.0
class FixedAmountTimeWindowsGenerator(TimeWindowsGenerator):
    def __init__(
        self,
        number_of_windows: int,
        window_widths: List[float],
        window_offset: float,
        end_of_service_time: float
    ):
        self.number_of_windows = number_of_windows
        self.window_widths = window_widths
        self.window_offset = window_offset
        self.end_of_service_time = end_of_service_time


    def generate(self, state: State) -> List[TimeWindow]:
        time_windows = set()
        cont = 0
        self.calculate_window_withs(state)
            
        for window_width in self.window_widths:
            #print("window_width", window_width)
            if window_width <= 0:
                raise ValueError("Window width must be positive.")
            for window_number in range(0, self.number_of_windows):
                end = min(state.time + window_number * self.window_offset + window_width, self.end_of_service_time, request_cutoff_time)
                beginning = max(end - window_width, state.time)

                beginning = round(beginning, 10)
                end = round(end, 10)
                if self.end_of_service_time < beginning:
                    break
                #time_windows.append(TimeWindow(beginning, end))
                time_windows.add((beginning, end))
                cont += 1
        
        time_windows = [TimeWindow(b, e) for b, e in sorted(time_windows)]

        return time_windows
    
    def calculate_window_withs(self, state: State) -> List[float]:
        if self.window_widths is None:
            max_driver_connection_time = state.get_driver_max_connection_time()
            self.window_widths = [
                x * self.window_offset
                for x in range(1, int(max_driver_connection_time / self.window_offset) + 1)
            ]
        