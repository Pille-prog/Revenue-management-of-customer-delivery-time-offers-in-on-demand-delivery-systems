from generate.addresses.base import Decorator


class FixedLocationAddressesGeneratorDecorator(Decorator):
    def __init__(self, wrapee, locations):
        self.wrapee = wrapee
        self.locations = locations

        self.index = 0


    def generate_location(self):
        location = self.locations[self.index]

        self.index += 1

        return location
