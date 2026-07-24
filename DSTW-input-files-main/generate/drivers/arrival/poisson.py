from generate.drivers.base import Decorator
from generate.utils.arrival.poisson import generate_exponential_time
import numpy as np


class PoissonArrivalsDriversDecorator(Decorator):
    def __init__(self, wrapee, rate):
        self.wrapee = wrapee
        self.rate = rate


    def generate_next_arrival_time(self, time):
        return time +  generate_exponential_time(self.rate)
