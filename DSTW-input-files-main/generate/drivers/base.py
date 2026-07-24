class DriverParameters:
    def __init__(self, id, login_time, logout_time, store_choice_probability):
        self.id = id
        self.login_time = login_time
        self.logout_time = logout_time
        self.store_choice_probability = store_choice_probability


    def __repr__(self):
        return (f"DRIVER;{self.id};{self.login_time:.2f};{self.logout_time:.2f};"
                f"{self.store_choice_probability:.2f}")


class DriversGeneratorInterface:
    def generate(self, *args):
        raise NotImplementedError


    def generate_preconnected(self, *args):
        raise NotImplementedError


    def generate_store_choice_probability(self, *args):
        raise NotImplementedError


    def generate_logout_time(self, time, *args):
        raise NotImplementedError


    def generate_next_arrival_time(self, time, *args):
        raise NotImplementedError


class Decorator(DriversGeneratorInterface):
    def __init__(self, wrapee):
        self.wrapee = wrapee


    def generate(self, *args):
        return self.wrapee.generate(*args)


    def generate_preconnected(self, *args):
        return self.wrapee.generate_preconnected(*args)


    def generate_store_choice_probability(self, *args):
        return self.wrapee.generate_store_choice_probability(*args)


    def generate_logout_time(self, time, *args):
        return self.wrapee.generate_logout_time(time, *args)


    def generate_next_arrival_time(self, time, *args):
        return self.wrapee.generate_next_arrival_time(time, *args)


class DriversGeneratorDecorator(Decorator):
    def generate_preconnected(self, num):
        parameters = []
        for id in range(num):
            store_choice_probability = self.generate_store_choice_probability()
            logout_time = self.generate_logout_time(0.0)

            params = DriverParameters(
                id, 0.0, logout_time, store_choice_probability
            )
            parameters.append(params)
        return parameters


    def generate(self, cutoff_time, id=0):
        parameters = []

        login_time = self.generate_next_arrival_time(0.0)
        while login_time < cutoff_time:
            store_choice_probability = self.generate_store_choice_probability()
            logout_time = self.generate_logout_time(login_time)

            params = DriverParameters(
                id, login_time, logout_time, store_choice_probability
            )
            parameters.append(params)

            id += 1
            login_time = self.generate_next_arrival_time(login_time)
        return parameters
