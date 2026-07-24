import numpy as np


def generate_exponential_time(poisson_rate):
    return np.random.exponential(1/poisson_rate)
