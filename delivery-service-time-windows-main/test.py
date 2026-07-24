from scripts.policies import (
    myopic_policy,
    semi_myopic_policy,
    vfa_policy)
from scripts.simulation import SIMULATION_SETTINGS
import sys
from lib.platform.training_platform import TrainingPlatform
from lib.stats.stats import Stats
import os
import json
from lib.policies.state_features_extractor import STATE_FEATURES_EXTRACTORS
from concurrent.futures import ProcessPoolExecutor

# Obtener la ruta absoluta del directorio donde está este script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REALIZATIONS_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "realizations"))
RESULTS_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "results"))
TRAINING_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "training"))
STATE_COST_PAIRS_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "state-cost-pairs"))


POLICIES = {
    "myopic": myopic_policy,
    "semi-myopic": semi_myopic_policy,
    "vfa": vfa_policy,
    "vfa-with-exploration": vfa_policy,
    "vfa-with-experience-replay": vfa_policy,
    "vfa-with-exploration-and-experience-replay": vfa_policy,
}


def realization_path(experiment, instance, realization):
    return os.path.join(REALIZATIONS_DIR, str(experiment), str(instance), f"{realization}.txt")


def results_dir(experiment, instance, setting, policy, features_version):
    if policy[:3] == "vfa":
        return os.path.join(RESULTS_DIR, str(experiment), str(instance), str(setting), policy, features_version)
    return os.path.join(RESULTS_DIR, str(experiment), str(instance), str(setting), policy)


def results_path(experiment, instance, setting, policy, features_version, realization):
    return os.path.join(results_dir(experiment, instance, setting, policy, features_version), f"{realization}.json")


def state_cost_pairs_dir(experiment, instance, setting, policy, features_version):
    return os.path.join(STATE_COST_PAIRS_DIR, str(experiment), str(instance), str(setting), policy, features_version)


def state_cost_pairs_path(experiment, instance, setting, policy, features_version, realization):
    return os.path.join(state_cost_pairs_dir(experiment, instance, setting, policy, features_version), f"{realization}.json")


def test(experiment, instance, setting, _policy, features_version, model, realization):
    stats = Stats()

    instantiated_settings = SIMULATION_SETTINGS[setting]()
    policy = POLICIES[_policy](instantiated_settings, features_version)

    platform = TrainingPlatform(
        state_features_extractor = STATE_FEATURES_EXTRACTORS[features_version]()
    )

    if model != 'None':
        policy.load_model(
            os.path.join(TRAINING_DIR, str(experiment), str(instance), str(setting), 
                        _policy, features_version, "models", f"{model}.json")
        )

    platform.load_realization(realization_path(experiment, instance, realization))
    platform.simulate(instantiated_settings, stats,policy)

    #try:
    #    os.makedirs(
    #        state_cost_pairs_dir(experiment, instance, setting, _policy, features_version),
    #        exist_ok=False
    #    )
    #except FileExistsError:
    #    pass

    #X, y = platform.training_pairs

    #with open(
    #    state_cost_pairs_path(experiment, instance, setting, _policy, features_version, realization),
    #    "w"
    #) as file:
    #    json.dump({"X": X, "y": y}, file, indent=2)

    try:
        os.makedirs(
            results_dir(experiment, instance, setting, _policy, features_version),
            exist_ok=False
        )
    except FileExistsError:
        pass

    with open(
        results_path(experiment, instance, setting, _policy, features_version, realization), "w"
    ) as file:
        json.dump(stats.kpis_to_json(), file, indent=4)


def main(args):
    test(*args)


if __name__ == "__main__":
    experiment = int(sys.argv[1])
    instance = int(sys.argv[2])
    setting = int(sys.argv[3])
    policy = sys.argv[4]
    features_version = sys.argv[5]
    model = sys.argv[6]
    first_realization = int(sys.argv[7])
    last_realization = int(sys.argv[8])

    args = [
        [experiment, instance, setting, policy, features_version, model, realization]
        for realization in range(first_realization, last_realization + 1)
    ]
    

    with ProcessPoolExecutor() as executor:
        [None for _ in executor.map(main, args)]

