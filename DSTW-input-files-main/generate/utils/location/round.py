import numpy as np
from generate.utils.location.base import Location


def generate_uniform_round_location(radius):
    r = radius * np.random.uniform(0, 1)**0.5
    theta = np.random.uniform(0, 2 * np.pi)

    x = round(r * np.cos(theta), 2)
    y = round(r * np.sin(theta), 2)

    return Location(x, y)
