class CustomerParameters:
    def __init__(self, id, betas, probability_of_acceptance):
        self.id = id
        self.betas = betas
        self.probability_of_acceptance = probability_of_acceptance


    def __repr__(self):
        return (f"CUSTOMER;{self.id};{self.betas[0]:.2f};{self.betas[1]:.2f};"
                f"{self.probability_of_acceptance:.2f}")


class CustomersGeneratorInterface:
    def generate(self, *args):
        raise NotImplementedError


    def generate_betas(self, *args):
        raise NotImplementedError


    def generate_probability_of_acceptance(self, *args):
        raise NotImplementedError


class Decorator(CustomersGeneratorInterface):
    def __init__(self, wrapee):
        self.wrapee = wrapee


    def generate(self, *args):
        return self.wrapee.generate(*args)


    def generate_betas(self, *args):
        return self.wrapee.generate_betas(*args)


    def generate_probability_of_acceptance(self, *args):
        return self.wrapee.generate_probability_of_acceptance(*args)


class CustomersGeneratorDecorator(Decorator):
    def generate(self, number_of_customers):
        parameters = []

        for id in range(number_of_customers):
            betas = self.generate_betas()
            probability_of_acceptance = self.generate_probability_of_acceptance()

            params = CustomerParameters(
                id,
                betas,
                probability_of_acceptance
            )
            parameters.append(params)
        return parameters
