import random
REQUESTS_CUTOFF_TIME = 14.0
DRIVERS_CUTOFF_TIME = 14.0


class InstanceParameters:
    def __init__(
        self,
        store_parameters,
        home_parameters,
        customer_parameters,
        request_parameters,
        driver_parameters
    ):
        self.stores = store_parameters
        self.homes = home_parameters
        self.customers = customer_parameters
        self.requests = request_parameters
        self.drivers = driver_parameters


    @classmethod
    def from_json(cls, params):
        store_parameters = StoreParameters(params['stores']['locations'])
        home_parameters = HomeParameters(
            params['homes']['radius']
        )
        customer_parameters = CustomerParameters(
            [
                params['customers']['beta']['0']['mean'],
                params['customers']['beta']['1']['mean']
            ],
            [
                params['customers']['beta']['0']['interval_width'],
                params['customers']['beta']['1']['interval_width']
            ],
        )
        request_parameters = RequestParameters(
            params['requests']['arrival_rate'],
            params['requests']['cutoff_time']
        )
        driver_parameters = DriverParameters(
            params['drivers']['arrival_rate'],
            params['drivers']['length_of_stay']['mean'],
            params['drivers']['length_of_stay']['interval_width'],
            params['drivers']['cutoff_time']

        )

        return cls(
            store_parameters,
            home_parameters,
            customer_parameters,
            request_parameters,
            driver_parameters
        )


    def to_json(self):
        return {
            'stores': {
                'locations': self.stores.locations
            },
            'homes': {
                'radius': self.homes.radius
            },
            'customers': {
                'beta': {
                    '0': {
                        'mean': self.customers.beta_means[0],
                        'interval_width': self.customers.beta_interval_widths[0],
                    },
                    '1': {
                        'mean': self.customers.beta_means[1],
                        'interval_width': self.customers.beta_interval_widths[1],
                    }
                }
            },
            'requests': {
                'arrival_rate': self.requests.arrival_rate,
                'cutoff_time': self.requests.cutoff_time
            },
            'drivers': {
                'arrival_rate': self.drivers.arrival_rate,
                'length_of_stay': {
                    'mean': self.drivers.length_of_stay_mean,
                    'interval_width': self.drivers.length_of_stay_interval_width
                },
                'cutoff_time': self.drivers.cutoff_time
            }
        }


class StoreParameters:
    def __init__(self, locations):
        self.locations = locations


class HomeParameters:
    def __init__(self, radius):
        self.radius = radius


class CustomerParameters:
    def __init__(
        self,
        beta_means,
        beta_interval_widths,
    ):
        self.beta_means = beta_means
        self.beta_interval_widths = beta_interval_widths


    @property
    def beta_range(self):
        return [
            [
                self.beta_means[0] - 0.5 * self.beta_interval_widths[0],
                self.beta_means[0] + 0.5 * self.beta_interval_widths[0]
            ],
            [
                self.beta_means[1] - 0.5 * self.beta_interval_widths[1],
                self.beta_means[1] + 0.5 * self.beta_interval_widths[1]
            ]
        ]


class RequestParameters:
    def __init__(self, arrival_rate, cutoff_time):
        self.arrival_rate = arrival_rate
        self.cutoff_time = cutoff_time


class DriverParameters:
    def __init__(
        self,
        arrival_rate,
        length_of_stay_mean,
        length_of_stay_interval_width,
        cutoff_time
    ):
        self.arrival_rate = arrival_rate
        self.length_of_stay_mean = length_of_stay_mean
        self.length_of_stay_interval_width = length_of_stay_interval_width
        self.cutoff_time = cutoff_time


    @property
    def length_of_stay_range(self):
        return [
            self.length_of_stay_mean - 0.5 * self.length_of_stay_interval_width,
            self.length_of_stay_mean + 0.5 * self.length_of_stay_interval_width,
        ]



def instance_parameters_iterator(SA_params):
    for request_params, driver_params in \
        congestion_and_workforce_parameters_iterator(SA_params):
        for store_params in store_parameters_iterator(SA_params):
            for home_params in home_parameters_iterator(SA_params):
                for customer_params in customer_parameters_iterator(SA_params):
                    yield InstanceParameters(
                        store_params,
                        home_params,
                        customer_params,
                        request_params,
                        driver_params
                    )


def store_parameters_iterator(sensitivity_analysis_params):
    for locations in [sensitivity_analysis_params['store']['locations']]:
        yield StoreParameters(locations)


def home_parameters_iterator(sensitivity_analysis_params):
    for radius in sensitivity_analysis_params['home']['radiuses']:
        yield HomeParameters(radius)


def customer_parameters_iterator(sensitivity_analysis_params):
    for means in sensitivity_analysis_params['customer']['beta']['means']:
        for width in sensitivity_analysis_params['customer']['beta']['interval_widths']:
            yield CustomerParameters(means, width)


def congestion_and_workforce_parameters_iterator(sensitivity_analysis_params):
    congestion_params = sensitivity_analysis_params['congestion']
    workforce_params = sensitivity_analysis_params['workforce']

def congestion_and_workforce_parameters_iterator(sensitivity_analysis_params):
    # Valores fijos
    DRIVERS_ARRIVAL_RATES = [1, 1.5, 2]
    REQUESTS_ARRIVAL_RATES = [10, 12, 14, 16]

    DRIVERS_LENGTHS_OF_STAY = [3.0]

    for drivers_arrival_rate in DRIVERS_ARRIVAL_RATES:
        for drivers_length_of_stay in DRIVERS_LENGTHS_OF_STAY:
            for requests_arrival_rate in REQUESTS_ARRIVAL_RATES:
                yield [
                    RequestParameters(
                        requests_arrival_rate,
                        REQUESTS_CUTOFF_TIME
                    ),
                    DriverParameters(
                        drivers_arrival_rate,
                        drivers_length_of_stay,
                        2.0,
                        DRIVERS_CUTOFF_TIME
                    )
                ]


def random_instance_parameters_iterator(SA_params):
    # RANGOS DEFINIDOS MANUALMENTE
    REQUESTS_ARRIVAL_MIN, REQUESTS_ARRIVAL_MAX = 12, 15
    DRIVERS_ARRIVAL_MIN, DRIVERS_ARRIVAL_MAX = 1.0, 2.0

    # Parámetros aleatorizados fijos
    beta1_mean = -1.1 , beta1_width = 0.2
    length_of_stay_mean = 3.0 , length_of_stay_width = 2.0

    for _ in range(10):

        # ========== STORE ==========
        locations = SA_params["store"]["locations"]
        store_params = StoreParameters(locations)

        # ========== HOME ==========
        radius = SA_params["home"]["radiuses"][0]  # fijo
        home_params = HomeParameters(radius)

        # ========== CUSTOMERS ==========
        # Tu JSON tiene:
        # "means": [[5, -1.1], [5, -1.3], [5, -1.5]]
        # siempre beta0 = 5, beta1 original no importa
        beta0_mean = SA_params["customer"]["beta"]["means"][0][0]
        beta0_width = SA_params["customer"]["beta"]["interval_widths"][0][0]

        customer_params = CustomerParameters(
            beta_means=[beta0_mean, beta1_mean],
            beta_interval_widths=[beta0_width, beta1_width],
        )

        # ========== REQUESTS ==========
        request_arrival_rate = random.uniform(
            REQUESTS_ARRIVAL_MIN, REQUESTS_ARRIVAL_MAX
        )
        request_params = RequestParameters(
            request_arrival_rate,
            REQUESTS_CUTOFF_TIME
        )

        # ========== DRIVERS ==========
        driver_arrival_rate = random.uniform(
            DRIVERS_ARRIVAL_MIN, DRIVERS_ARRIVAL_MAX
        )

        driver_params = DriverParameters(
            driver_arrival_rate,
            length_of_stay_mean,
            length_of_stay_width,
            DRIVERS_CUTOFF_TIME
        )

        yield InstanceParameters(
            store_params,
            home_params,
            customer_params,
            request_params,
            driver_params
        )



