from generate.customers.base import Decorator
import numpy as np


class UniformBetasCustomersDecorator(Decorator):
    def __init__(self, wrapee, beta0_range, beta1_range):
        self.wrapee = wrapee

        self.beta0_range = beta0_range
        self.beta1_range = beta1_range


    def generate_betas(self):
        beta0 = np.random.uniform(*self.beta0_range)
        beta1 = np.random.uniform(*self.beta1_range)

        return beta0, beta1
