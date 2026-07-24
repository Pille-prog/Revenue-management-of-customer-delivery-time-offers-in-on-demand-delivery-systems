from generate.drivers.base import Decorator
import numpy as np


class UniformLengthOfStayDriversDecorator(Decorator):
    def __init__(self, wrapee, length_of_stay_range):
        self.wrapee = wrapee
        self.a, self.b = length_of_stay_range

    def generate_logout_time(self, time):
        los = np.random.uniform(self.a, self.b)
        return round(time + los, 2)
