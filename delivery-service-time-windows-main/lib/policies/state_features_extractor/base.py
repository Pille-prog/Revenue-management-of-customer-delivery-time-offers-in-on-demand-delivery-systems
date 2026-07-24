from lib.state.state import State
from typing import List


class StateFeaturesExtractor:
    def extract(self, state: State) -> List[float]:
        raise NotImplementedError


    @property
    def dimension(self) -> int:
        return len(self.features)


    def features(self) -> List[str]:
        raise NotImplementedError
