from generate.addresses.base import AddressParameters, AddressesGeneratorDecorator


class HomeParameters(AddressParameters):
    @property
    def type(self):
        return "HOME"


class HomesGeneratorDecorator(AddressesGeneratorDecorator):
    def parameters(self, id, location):
        return HomeParameters(id, location)
