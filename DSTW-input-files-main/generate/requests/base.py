class RequestParameters:
    def __init__(self, id, arrival_time, store_choice_probability):
        self.id = id
        self.arrival_time = arrival_time
        self.store_choice_probability = store_choice_probability


    def __repr__(self):
        return f"REQUEST;{self.id};{self.arrival_time:.2f};{self.store_choice_probability:.2f}"


class RequestsGeneratorInterface:
    def generate(self, *args):
        raise NotImplementedError


    def generate_store_choice_probability(self, *args):
        raise NotImplementedError


    def generate_next_arrival_time(self, time, *args):
        raise NotImplementedError


class Decorator(RequestsGeneratorInterface):
    def __init__(self, wrapee):
        self.wrapee = wrapee


    def generate(self, *args):
        return self.wrapee.generate(*args)


    def generate_store_choice_probability(self, *args):
        return self.wrapee.generate_store_choice_probability(*args)


    def generate_next_arrival_time(self, time, *args):
        return self.wrapee.generate_next_arrival_time(time, *args)


class RequestsGeneratorDecorator(Decorator):
    def generate(self, cutoff_time):
        id = 0
        parameters = []

        arrival_time = self.generate_next_arrival_time(0.0)
        while arrival_time < cutoff_time:
            store_choice_probability = self.generate_store_choice_probability()

            params = RequestParameters(id, arrival_time, store_choice_probability)
            parameters.append(params)

            id += 1
            arrival_time = self.generate_next_arrival_time(arrival_time)
        return parameters
