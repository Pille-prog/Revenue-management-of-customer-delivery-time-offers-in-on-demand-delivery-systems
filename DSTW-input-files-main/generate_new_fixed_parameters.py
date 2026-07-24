import sys
import json
import os
from generate.parameters.utils import instance_parameters_iterator, random_instance_parameters_iterator
from params import EXPERIMENTS_DIR, PARAMETERS_DIR


if __name__ == "__main__":
    experiment = sys.argv[1]

    with open(f"{EXPERIMENTS_DIR}/{experiment}.json", 'r') as file:
        sensitivity_analysis_parameters = json.load(file)

    os.makedirs(f"{PARAMETERS_DIR}/{experiment}", exist_ok=True)

    for index, instance_parameters in enumerate(random_instance_parameters_iterator(
        sensitivity_analysis_parameters
    )):
        with open(f"{PARAMETERS_DIR}/{experiment}/{index}.json", "w") as file:
            json.dump(instance_parameters.to_json(), file, indent=4)
