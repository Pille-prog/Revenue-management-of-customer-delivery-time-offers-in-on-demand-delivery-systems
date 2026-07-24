from pathlib import Path
import json
import os
from concurrent.futures import ProcessPoolExecutor
import sys
import pandas as pd
from collections import defaultdict
from lib.policies.state_features_extractor import STATE_FEATURES_EXTRACTORS


TRAINING_DIR = "../training"
LAST_MODELS_DIR = "../last-models"


def models_dir(experiment, instance, setting, policy, features_version):
    return f"{TRAINING_DIR}/{experiment}/{instance}/{setting}/{policy}/{features_version}/models"


def build_last_models_dataframe(
    experiment,
    features_version,
    instances,
    settings,
    policies,
    model_number
) -> pd.DataFrame:
    data = defaultdict(list)

    for instance in instances:
        for setting in settings:
            for policy in policies:
                dir_path = models_dir(
                    experiment,
                    instance,
                    setting,
                    policy,
                    features_version
                )

                _model_number = model_number
                if not os.path.isfile(f"{dir_path}/{model_number}.json"):
                    _model_number = len([path for path in Path(dir_path).glob('*')]) - 1

                with open(f"{dir_path}/{_model_number}.json", "r") as file:
                    model = json.load(file)

                data["Instance"].append(instance)
                data["Setting"].append(setting)
                data["Policy"].append(policy)
                data["Model"].append(_model_number)

                for coeff, feature in zip(
                    model,
                    ["Intercept"] + STATE_FEATURES_EXTRACTORS[features_version]().features
                ):
                    data[feature].append(coeff)

    return pd.DataFrame.from_dict(data)


def run(args):
    experiment, features_version, _, _, _, _ = args
    df = build_last_models_dataframe(*args)

    try:
        os.makedirs(f"{LAST_MODELS_DIR}/{experiment}")
    except FileExistsError:
        pass

    df.to_excel(f"{LAST_MODELS_DIR}/{experiment}/{features_version}.xlsx")


if __name__ == "__main__":
    experiment = int(sys.argv[1])
    features_version = sys.argv[2]

    first_instance, last_instance = sys.argv[3].split(",")
    instances = [instance for instance in range(int(first_instance), int(last_instance) + 1)]

    first_setting, last_setting = sys.argv[4].split(",")
    settings = [setting for setting in range(int(first_setting), int(last_setting) + 1)]

    policies = sys.argv[5].split(",")

    model_number = int(sys.argv[6])

    run([
        experiment,
        features_version,
        instances,
        settings,
        policies,
        model_number
    ])
