from generate.drivers.base import Decorator
import numpy as np


class UniformStoreChoiceProbabilityRequestsGeneratorDecorator(Decorator):
    def generate_store_choice_probability(self):
        return np.random.uniform(0, 1)
