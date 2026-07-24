from pathlib import Path
import json
import os
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import sys
from typing import Dict
import pandas as pd


TRAINING_DIR = "../training"
TRAINING_COSTS_DIR = "../training-costs"


def kpis_dir(experiment, instance, setting, policy, features_version):
    return f"{TRAINING_DIR}/{experiment}/{instance}/{setting}/{policy}/{features_version}/kpis"


def file_paths_in_dir(dir_path: str):
    file_paths = [path for path in Path(dir_path).glob('*')]

    for file_path in sorted(file_paths, key=lambda path: int(path.stem)):
        yield file_path


def build_cost_files(experiment, instance, setting, policy, features_version):
    costs = []

    for _path in file_paths_in_dir(kpis_dir(experiment, instance, setting, policy, features_version)):
        with open(_path, "r") as file:
            kpis = json.load(file)

        costs.append(kpis["Cost"])

    df = pd.DataFrame.from_dict(costs)

    training_costs_dir = f"{TRAINING_COSTS_DIR}/{experiment}/{instance}/{setting}"
    if not os.path.exists(training_costs_dir):
        os.makedirs(training_costs_dir)

    df.to_csv(
        f"{training_costs_dir}/{policy}.{features_version}.zip",
        compression={"method": "zip", "archive_name": "kpis.csv"}
    )


if __name__ == "__main__":
    experiment = int(sys.argv[1])
    instance = int(sys.argv[2])
    policy = sys.argv[3]
    features_version = sys.argv[4]
    setting = int(sys.argv[5])

    build_cost_files(experiment, instance, setting, policy, features_version)
