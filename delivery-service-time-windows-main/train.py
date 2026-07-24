from scripts.policies import (
    vfa_policy,
    vfa_with_exploration_policy,
    vfa_with_experience_replay_policy,
    vfa_with_exploration_and_experience_replay_policy)
from scripts.simulation import SIMULATION_SETTINGS
import sys
from lib.stats.stats import Stats
import os
import json
from lib.platform.training_platform import TrainingPlatform
from lib.policies.state_features_extractor import STATE_FEATURES_EXTRACTORS
import test_best_theta

# Obtener la ruta absoluta del directorio donde está este script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REALIZATIONS_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "realizations"))
TRAINING_RESULTS_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "training"))

POLICIES = {
    "vfa": vfa_policy,
    "vfa-with-exploration": vfa_with_exploration_policy,
    "vfa-with-experience-replay": vfa_with_experience_replay_policy,
    "vfa-with-exploration-and-experience-replay": \
        vfa_with_exploration_and_experience_replay_policy
}

first_test_episode = 15200
last_test_episode = 15300
def realization_path(experiment, instance, realization):
    return os.path.join(REALIZATIONS_DIR, str(experiment), str(instance), f"{realization}.txt")


def training_results_dir(experiment, instance, setting, policy, features_version):
    return os.path.join(TRAINING_RESULTS_DIR, str(experiment), str(instance), str(setting), policy, features_version)


def get_last_model_number(dir_path):
    num_models = len(os.listdir(dir_path))

    return max(-1, num_models - 10)


def train(
    experiment,
    instance,
    _setting,
    _policy,
    features_version,
    num_episodes
):

    platform = TrainingPlatform(
        state_features_extractor = STATE_FEATURES_EXTRACTORS[features_version]()
    )

    stats = Stats()
    setting = SIMULATION_SETTINGS[_setting]()
    policy = POLICIES[_policy](setting, features_version)
    _training_results_dir = training_results_dir(experiment, instance, _setting, _policy, features_version)
    models_dir = os.path.join(_training_results_dir, "models")
    kpis_dir = os.path.join(_training_results_dir, "kpis")
    best_theta_dir = os.path.join(_training_results_dir, "BestTheta")
    mean_episode_errors_dir = os.path.join(_training_results_dir, "MeanEpisodeErrors")

    try:
        os.makedirs(models_dir, exist_ok=False)
        os.makedirs(kpis_dir, exist_ok=False)
        os.makedirs(best_theta_dir, exist_ok=True)
        os.makedirs(mean_episode_errors_dir, exist_ok=True)
    except FileExistsError:
        pass

    last_model_number = get_last_model_number(models_dir)
    if last_model_number >= 0:
        try:
            with open(os.path.join(models_dir, f"{last_model_number}.json"), "r") as file:
                params = json.load(file)

            if isinstance(params, list):
                last_model_number = -1
            else:
                policy.load_model(os.path.join(models_dir, f"{last_model_number}.json"))
        except json.decoder.JSONDecodeError:
            #print(f"Error at {models_dir}/{last_model_number}.json")
            last_model_number = -1

    if policy.stepper is not None:
        for _ in range(last_model_number + 1):
            policy.step_epsilon()
    #print("esto se esta ejecutando")
    #print("last_model_number", last_model_number)
    cont = 0
    best_value = float("inf")

    for realization in range(last_model_number + 1, num_episodes):
        platform.load_realization(realization_path(experiment, instance, realization))
        platform.simulate(setting, stats, policy, realization)

        X, y = platform.training_pairs
        policy.train(X, y)

        mean_episode_error = policy.future_cost_estimator.model.mean_episode_error

        #print(policy.future_cost_estimator.model.mean_episode_error)

        with open(os.path.join(mean_episode_errors_dir, f"{realization}.json"), "w") as file:
            json.dump({
                "episode": realization,
                "mean_episode_error": mean_episode_error
            }, file, indent=2)

        # 1) Guarda el modelo del episodio actual ANTES de evaluar
        with open(os.path.join(models_dir, f"{realization}.json"), "w") as file:
            json.dump(policy.parameters, file, indent=2)

        # 2) Evalúa cada 100 episodios (episodios 99, 199, ... si tu index arranca en 0)
        if (realization + 1) % 100 == 0:
            #print("Se simuló episodio", realization, "- Evaluación de best theta")

            avg_test_cost = test_best_theta.run_avg_cost(
                experiment=experiment,
                instance=instance,
                setting=_setting,         # id (int)
                policy=_policy,           # nombre (str)
                features_version=features_version,
                model=str(realization),   # evalúa el modelo recién guardado
                first_realization=first_test_episode,
                last_realization=last_test_episode
            )

            #print("avg test cost", avg_test_cost)

            if avg_test_cost is not None and avg_test_cost < best_value:
                best_value = avg_test_cost
                with open(os.path.join(best_theta_dir, f"{realization}.json"), "w") as file:
                    json.dump({
                        "parameters": policy.parameters,
                        "avg_test_cost": avg_test_cost,
                        "episode": realization
                    }, file, indent=2)

        # 3) KPIs por episodio
        with open(os.path.join(kpis_dir, f"{realization}.json"), "w") as file:
            json.dump(stats.kpis_to_json(), file, indent=4)

        cont += 1


if __name__ == "__main__":
    experiment = int(sys.argv[1])
    instance = int(sys.argv[2])
    setting = int(sys.argv[3])
    policy = sys.argv[4]
    features_version = sys.argv[5]
    num_episodes = int(sys.argv[6])

    train(experiment, instance, setting, policy, features_version, num_episodes)
