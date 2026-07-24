class AddressParameters:
    def __init__(self, id, location):
        self.id = id
        self.location = location


    @property
    def type(self):
        raise NotImplementedError


    def __repr__(self):
        return f"{self.type};{self.id};{self.location.x:.2f};{self.location.y:.2f}"


class AddressGeneratorInterface:
    def generate(self, *args):
        raise NotImplementedError


    def generate_location(self, *args):
        raise NotImplementedError


class Decorator(AddressGeneratorInterface):
    def __init__(self, wrapee, *args):
        self.wrapee = wrapee


    def generate(self, *args):
        return self.wrapee.generate(*args)


    def generate_location(self, *args):
        return self.wrapee.generate_location(*args)


class AddressesGeneratorDecorator(Decorator):
    def parameters(self, id, location):
        raise NotImplementedError


    def generate(self, number_of_addresses):
        parameters = []
        for id in range(number_of_addresses):
            location = self.generate_location()

            params = self.parameters(id, location)
            parameters.append(params)
        return parameters
