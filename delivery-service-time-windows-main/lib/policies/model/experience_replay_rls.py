from .rls import RLS
from typing import List, Tuple, Iterator
import numpy as np
import json
from collections import deque


class ExperienceReplayRLS(RLS):
    def __init__(
        self,
        number_of_features: int,
        epsilon: float,
        _lambda: float,
        buffer_size: int,
        sample_size: int
    ):
        super().__init__(number_of_features, epsilon, _lambda)

        self.buffer = deque(maxlen=buffer_size)
        self.sample_size = sample_size


    def train(self, X: List[List[float]], y: List[float]):
        self._store_in_buffer(zip(X, y))

        indexes = np.random.choice(
            len(self.buffer),
            min(self.sample_size, len(self.buffer))
        ).tolist()

        for index in indexes:
            Xi, yi = self.buffer[index]
            self._execute_training_step(Xi, yi)


    def _store_in_buffer(self, pairs: Iterator[Tuple[List[float], float]]):
        for Xi, yi in pairs:
            self.buffer.append([Xi, yi])
