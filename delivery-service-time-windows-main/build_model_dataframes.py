from pathlib import Path
import json
import os
from concurrent.futures import ProcessPoolExecutor
import sys
import pandas as pd


TRAINING_DIR = "../training"
MODELS_ANALYSIS_DIR = "../models-analysis"


def models_dir(experiment, instance, setting, policy, features_version):
    return f"{TRAINING_DIR}/{experiment}/{instance}/{setting}/{policy}/{features_version}/models"


def file_paths_in_dir(dir_path: str):
    file_paths = [path for path in Path(dir_path).glob('*')]

    for file_path in sorted(file_paths, key=lambda path: int(path.stem)):
        yield file_path


def build_model_analysis_files(experiment, instance, setting, policy, features_version):
    models = []

    for path in file_paths_in_dir(models_dir(experiment, instance, setting, policy, features_version)):
        with open(path, "r") as file:
            model = json.load(file)

        models.append(model["theta"])

    df = pd.DataFrame(models)

    models_analysis_dir = f"{MODELS_ANALYSIS_DIR}/{experiment}/{instance}/{setting}"
    if not os.path.exists(models_analysis_dir):
        os.makedirs(models_analysis_dir)

    df.to_csv(
        f"{models_analysis_dir}/{policy}.{features_version}.zip",
        compression={"method": "zip", "archive_name": "models.csv"}
    )


if __name__ == "__main__":
    experiment = int(sys.argv[1])
    instance = int(sys.argv[2])
    policy = sys.argv[3]
    features_version = sys.argv[4]
    setting = int(sys.argv[5])

    build_model_analysis_files(experiment, instance, setting, policy, features_version)
