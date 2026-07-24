from generate.addresses.base import AddressParameters, AddressesGeneratorDecorator
from generate.utils.location.base import Location


class StoreParameters(AddressParameters):
    @property
    def type(self):
        return "STORE"


class StoresGeneratorDecorator(AddressesGeneratorDecorator):
    def parameters(self, id, location):
        return StoreParameters(id, location)


    def generate(self, locations):
        parameters = []
        for id, coords in enumerate(locations):
            location = Location(*coords)

            params = self.parameters(id, location)
            parameters.append(params)
        return parameters
