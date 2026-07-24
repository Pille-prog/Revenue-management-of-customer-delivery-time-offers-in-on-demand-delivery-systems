from generate.requests.base import Decorator
import numpy as np


class UniformStoreChoiceProbabilityDriversGeneratorDecorator(Decorator):
    def generate_store_choice_probability(self):
        return np.random.uniform(0, 1)
