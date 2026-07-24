from pathlib import Path
import json
import pandas as pd
from collections import defaultdict
import os
from concurrent.futures import ProcessPoolExecutor
from typing import List
import sys


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "results"))
EXCEL_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "excel"))
KPIS = [
    'Cost per request',
    'Rejection cost per request',
    #'Delay cost per request',
    "Travel time cost per request",
    'Fraction of accepted requests',
    'Fraction of on time deliveries',
    #'Delay per accepted request',
    #'Delay per late delivery',
    #'Delivery delays standard deviation',
    'Max delay',
    'Occupation',
    'Routing time per accepted request',
    #'Fraction of postponements',
    'Average time window offered',
    'Average time window accepted',
    'Average assignment time window offered',
    "Fraction of non-offered time windows",
    "Fraction of accepted requests of offered time windows",
    #'Average postponement time window offered',
    #'Average time postponed requests remain unassigned',
    'Average amount of loaded requests',
    'Max amount of loaded requests',
    'Average served requests per driver',
    'Served requests per driver standard deviation',
    'Response time',
    "Fraction of non-offered time windows due to no drivers",
    "Fraction of non-offered time windows due to large cost",
    "Fraction of non-offered time windows due to other reasons"
]



def file_paths_in_dir(dir_path: str):
    for file_path in Path(dir_path).glob('*'):
        yield file_path


def results_path(experiment: int, instance: int, setting: int, policy: str, features_version: str):
    path = f"{RESULTS_DIR}/{experiment}/{instance}/{setting}/{policy}"
    if features_version != "None":
        path += f"/{features_version}"

    return path


def load_results_data(path: str):
    data = defaultdict(list)

    for _path in file_paths_in_dir(path):
        with open(_path, "r") as file:
            stats = json.load(file)
            
        data["Realization"].append(int(_path.stem))
        for kpi in KPIS:
            data[kpi].append(stats.get(kpi))

    return data


def build_excel_files(
    experiment: int,
    instance: int,
    setting: int,
    policy: str,
    features_version: str
):
    excel_dir = f"{EXCEL_DIR}/{experiment}/{instance}/{setting}"
    if not os.path.exists(excel_dir):
        os.makedirs(excel_dir)

    path = results_path(experiment, instance, setting, policy, features_version)
    data = load_results_data(path)

    df = pd.DataFrame.from_dict(data)

    excel_path = f"{excel_dir}/{policy}"
    if features_version != "None":
        excel_path += f".{features_version}"

    df.to_excel(f"{excel_path}.xlsx", na_rep='NA')


if __name__ == "__main__":
    experiment = int(sys.argv[1])
    instance = int(sys.argv[2])
    setting = int(sys.argv[3])
    policy = sys.argv[4]
    features_version = sys.argv[5]

    build_excel_files(experiment, instance, setting, policy, features_version)
