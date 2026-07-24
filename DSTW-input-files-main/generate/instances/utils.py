import json
from generate.parameters.utils import InstanceParameters


def load_instance_parameters(path):
    with open(path, 'r') as file:
        parameters_json = json.load(file)

    return InstanceParameters.from_json(parameters_json)
