import os
from params import PARAMETERS_DIR, REALIZATIONS_DIR

from generate.instances.utils import load_instance_parameters

from generate.realizations.base import RealizationsGenerator

from generate.addresses.base import AddressGeneratorInterface
from generate.addresses.location.fixed import (
    FixedLocationAddressesGeneratorDecorator)
from generate.addresses.location.round import (
    RoundLocationAddressesGeneratorDecorator)

from generate.stores.base import StoresGeneratorDecorator

from generate.homes.base import HomesGeneratorDecorator

from generate.drivers.base import (
    DriversGeneratorInterface, DriversGeneratorDecorator)
from generate.drivers.length_of_stay.uniform import (
    UniformLengthOfStayDriversDecorator)
from generate.drivers.arrival.poisson import PoissonArrivalsDriversDecorator
from generate.drivers.store_choice_probability.uniform import (
    UniformStoreChoiceProbabilityDriversGeneratorDecorator)

from generate.customers.base import (
    CustomersGeneratorInterface, CustomersGeneratorDecorator)
from generate.customers.betas.uniform import UniformBetasCustomersDecorator
from generate.customers.probability_of_acceptance.uniform import (
    UniformProbabilityOfAcceptanceCustomersDecorator)

from generate.requests.base import (
    RequestsGeneratorInterface, RequestsGeneratorDecorator)
from generate.requests.arrival.poisson import PoissonArrivalsRequestsDecorator
from generate.requests.store_choice_probability.uniform import (
    UniformStoreChoiceProbabilityRequestsGeneratorDecorator)


def generate_realizations(experiment, instance, num_seeds):
    parameters_path = os.path.join(PARAMETERS_DIR, str(experiment), f"{instance}.json")

    params = load_instance_parameters(parameters_path)
    realizations_generator = build_realizations_generator(params)

    os.makedirs(os.path.join(REALIZATIONS_DIR, str(experiment), str(instance)), exist_ok=True)

    for seed in range(num_seeds):
        entities_list = realizations_generator.generate(params, seed)

        with open(
            os.path.join(REALIZATIONS_DIR, str(experiment), str(instance), f"{seed}.txt"), 'w'
        ) as file:
            for entities in entities_list:
                write_entities_to_file(entities, file)

            # Calculate and write average betas
            customers = entities_list[2]  # customers are the 3rd entity type
            beta_0_avg = sum(c.betas[0] for c in customers) / len(customers)
            beta_1_avg = sum(c.betas[1] for c in customers) / len(customers)
            file.write(f"AVG_BETAS;{beta_0_avg:.2f};{beta_1_avg:.2f}\n")
            #Agregamos el tiempo máximo de conexión de los conductores.
            los_width = params.drivers.length_of_stay_interval_width
            file.write(f"DRIVER_MAX_CONNECTION_TIME;{los_width/2 + params.drivers.length_of_stay_mean}\n")


def write_entities_to_file(entities, file):
    file.write(f"{len(entities)}\n")
    for entity in entities:
        file.write(f"{entity}\n")


def build_realizations_generator(params):
    stores_generator = build_stores_generator(params.stores)
    homes_generator = build_homes_generator(params.homes)
    customers_generator = build_customers_generator(params.customers)
    requests_generator = build_requests_generator(params.requests)
    drivers_generator = build_drivers_generator(params.drivers)

    return RealizationsGenerator(
        stores_generator,
        homes_generator,
        customers_generator,
        requests_generator,
        drivers_generator
    )


def build_stores_generator(stores):
    generator = AddressGeneratorInterface()
    generator = FixedLocationAddressesGeneratorDecorator(generator, stores.locations)

    return StoresGeneratorDecorator(generator)


def build_homes_generator(homes):
    generator = AddressGeneratorInterface()
    generator = RoundLocationAddressesGeneratorDecorator(generator, homes.radius)

    return HomesGeneratorDecorator(generator)


def build_drivers_generator(drivers):
    generator = DriversGeneratorInterface()
    generator = UniformStoreChoiceProbabilityDriversGeneratorDecorator(generator)
    generator = UniformLengthOfStayDriversDecorator(generator, drivers.length_of_stay_range)
    generator = PoissonArrivalsDriversDecorator(generator, drivers.arrival_rate)

    return DriversGeneratorDecorator(generator)


def build_customers_generator(customers):
    generator = CustomersGeneratorInterface()
    generator = UniformBetasCustomersDecorator(
        generator,
        customers.beta_range[0],
        customers.beta_range[1],
    )
    generator = UniformProbabilityOfAcceptanceCustomersDecorator(
        generator, *[0, 1]
    )

    return CustomersGeneratorDecorator(generator)


def build_requests_generator(requests):
    generator = RequestsGeneratorInterface()
    generator = PoissonArrivalsRequestsDecorator(generator, requests.arrival_rate)
    generator = UniformStoreChoiceProbabilityRequestsGeneratorDecorator(generator)

    return RequestsGeneratorDecorator(generator)
