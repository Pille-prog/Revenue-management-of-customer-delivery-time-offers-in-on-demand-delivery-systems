from generate.addresses.base import Decorator
from generate.utils.location.round import generate_uniform_round_location


class RoundLocationAddressesGeneratorDecorator(Decorator):
    def __init__(self, wrapee, radius):
        self.wrapee = wrapee
        self.radius = radius


    def generate_location(self):
        return generate_uniform_round_location(self.radius)
