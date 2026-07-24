from generate.customers.base import Decorator
import numpy as np


class UniformProbabilityOfAcceptanceCustomersDecorator(Decorator):
    def __init__(self, wrapee, inf_lim=0, sup_lim=1):
        self.wrapee = wrapee

        self.inf_lim = inf_lim
        self.sup_lim = sup_lim


    def generate_probability_of_acceptance(self):
        return np.random.uniform(self.inf_lim, self.sup_lim)
