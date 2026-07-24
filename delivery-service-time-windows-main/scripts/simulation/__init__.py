from .v0 import simulation_parameters as simulation_parameters_v0
from .v1 import simulation_parameters as simulation_parameters_v1
from .v2 import simulation_parameters as simulation_parameters_v2
from .v3 import simulation_parameters as simulation_parameters_v3
from .v4 import simulation_parameters as simulation_parameters_v4
from .v5 import simulation_parameters as simulation_parameters_v5


SIMULATION_SETTINGS = {
    0: simulation_parameters_v0,
    1: simulation_parameters_v1,
    2: simulation_parameters_v2,
    3: simulation_parameters_v3,
    4: simulation_parameters_v4,
    5: simulation_parameters_v5
}
