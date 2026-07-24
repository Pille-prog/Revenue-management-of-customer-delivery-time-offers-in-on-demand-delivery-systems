from pathlib import Path
import json
import pandas as pd
from collections import defaultdict
import sys
import os

# Obtener la ruta absoluta del directorio donde está este script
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


def results_path(
    experiment: int,
    instance: int,
    setting: int,
    policy: str,
    features_version: str
):
    if features_version != "None":
        return os.path.join(RESULTS_DIR, str(experiment), str(instance), str(setting), policy, features_version)
    return os.path.join(RESULTS_DIR, str(experiment), str(instance), str(setting), policy)


def load_results_data(path: str):
    data = defaultdict(list)

    for _path in file_paths_in_dir(path):
        with open(_path, "r") as file:
            stats = json.load(file)
            
        data["Realization"].append(int(_path.stem))
        for kpi in KPIS:
            data[kpi].append(stats.get(kpi))

    return data


def build_summary_excel_files(experiment: int, instance: int, setting: int):
    cost_per_request_distr_kpis = [
        'Min cost per request',
        'Max cost per request',
        'Cost per request standard deviation'
    ]

    summary_data = {
        "KPI": KPIS[:1] + cost_per_request_distr_kpis + KPIS[1:]
    }

    excel_dir = os.path.join(EXCEL_DIR, str(experiment), str(instance), str(setting))
    for excel_path in file_paths_in_dir(excel_dir):
        if excel_path.name == "summary.xlsx":
            continue
        df = pd.read_excel(excel_path, index_col=0)
        #print(repr(df.columns.tolist()))

        min_cost_per_request = df["Cost per request"].min()
        max_cost_per_request = df["Cost per request"].max()
        cost_per_request_stdev = df["Cost per request"].std()

        kpis = list(df.mean())[1:]
        cost_per_request_distr_stats = [
            min_cost_per_request,
            max_cost_per_request,
            cost_per_request_stdev
        ]

        policy = excel_path.stem
        summary_data[policy] = kpis[:1] + cost_per_request_distr_stats + kpis[1:]

    summary_df = pd.DataFrame.from_dict(summary_data)
    summary_df.to_excel(os.path.join(excel_dir, "summary.xlsx"), na_rep='NA')


    cost_per_request_distr_kpis = [
        'Min cost per request',
        'Max cost per request',
        'Cost per request standard deviation'
    ]


if __name__ == "__main__":
    experiment = int(sys.argv[1])
    instance = int(sys.argv[2])
    setting = int(sys.argv[3])

    build_summary_excel_files(experiment, instance, setting)
