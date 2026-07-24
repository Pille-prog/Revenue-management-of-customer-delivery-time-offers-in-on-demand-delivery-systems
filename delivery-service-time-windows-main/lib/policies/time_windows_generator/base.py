from typing import List
from lib.state.state import State
from lib.elements.time_window import TimeWindow


class TimeWindowsGenerator:
    def generate(self, state: State) -> List[TimeWindow]:
        raise NotImplementedError
