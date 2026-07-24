from pathlib import Path
import json
import pandas as pd
import os
import sys


TRAINING_DIR = "../training"
EXCEL_DIR = "../excel_mean_errors"


def mean_errors_path(experiment: int, instance: int, setting: int, policy: str, features_version: str):
    return f"{TRAINING_DIR}/{experiment}/{instance}/{setting}/{policy}/{features_version}/MeanEpisodeErrors"


def file_paths_in_dir(dir_path: str):
    for file_path in Path(dir_path).glob("*.json"):
        yield file_path


def load_mean_errors_data(path: str):
    data = {
        "Episode": [],
        "Mean Episode Error": []
    }

    for file_path in sorted(file_paths_in_dir(path), key=lambda p: int(p.stem)):
        with open(file_path, "r") as f:
            content = json.load(f)

        data["Episode"].append(content.get("episode"))
        data["Mean Episode Error"].append(content.get("mean_episode_error"))

    return data


# ✅ Nombre que pediste
def build_mean_error_excel(
    experiment: int,
    instance: int,
    setting: int,
    policy: str,
    features_version: str
):
    excel_dir = f"{EXCEL_DIR}/{experiment}/{instance}/{setting}"
    os.makedirs(excel_dir, exist_ok=True)

    path = mean_errors_path(experiment, instance, setting, policy, features_version)
    if not os.path.exists(path):
        raise FileNotFoundError(f"No existe la carpeta: {path}")

    data = load_mean_errors_data(path)
    df = pd.DataFrame(data)

    excel_path = f"{excel_dir}/MeanEpisodeErrors"
    if features_version != "None":
        excel_path += f".{features_version}"

    df.to_excel(f"{excel_path}.xlsx", index=False)


if __name__ == "__main__":
    experiment = int(sys.argv[1])
    instance = int(sys.argv[2])
    setting = int(sys.argv[3])
    policy = sys.argv[4]
    features_version = sys.argv[5]

    build_mean_error_excel(experiment, instance, setting, policy, features_version)
