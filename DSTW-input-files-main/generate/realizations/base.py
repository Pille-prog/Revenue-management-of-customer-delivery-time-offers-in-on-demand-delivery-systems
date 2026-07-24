import numpy as np

NUMBER_OF_PRECONNECTED_DRIVERS = 1


class RealizationsGenerator:
    def __init__(
        self,
        stores_generator,
        homes_generator,
        customers_generator,
        requests_generator,
        drivers_generator
    ):
        self.stores = stores_generator
        self.homes = homes_generator
        self.customers = customers_generator
        self.requests = requests_generator
        self.drivers = drivers_generator


    def generate(self, params, seed=None):
        if seed is not None:
            np.random.seed(seed)

        stores = self.stores.generate(params.stores.locations)

        requests = self.requests.generate(params.requests.cutoff_time)
        homes = self.homes.generate(len(requests))
        customers = self.customers.generate(len(requests))

        drivers = self.drivers.generate_preconnected(NUMBER_OF_PRECONNECTED_DRIVERS)
        drivers.extend(
            self.drivers.generate(
                params.drivers.cutoff_time, NUMBER_OF_PRECONNECTED_DRIVERS
            )
        )

        return [stores, homes, customers, requests, drivers]
