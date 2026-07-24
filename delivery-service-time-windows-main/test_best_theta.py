from scripts.policies import myopic_policy, semi_myopic_policy, vfa_policy
from scripts.simulation import SIMULATION_SETTINGS
from lib.platform.training_platform import TrainingPlatform
from lib.stats.stats import Stats
from lib.policies.state_features_extractor import STATE_FEATURES_EXTRACTORS
from concurrent.futures import ProcessPoolExecutor
import sys
import json
import os

# Obtener la ruta absoluta del directorio donde está este script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REALIZATIONS_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "realizations"))
TRAINING_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "training"))

POLICIES = {
    "myopic": myopic_policy,
    "semi-myopic": semi_myopic_policy,
    "vfa": vfa_policy,
    "vfa-with-exploration": vfa_policy,
    "vfa-with-experience-replay": vfa_policy,
    "vfa-with-exploration-and-experience-replay": vfa_policy,
}

def realization_path(experiment: int, instance: int, realization: int) -> str:
    return os.path.join(REALIZATIONS_DIR, str(experiment), str(instance), f"{realization}.txt")

def _kpi_cost_per_request(kpis: dict):
    """Devuelve el KPI de costo por solicitud usando varias claves posibles."""
    for key in ("Cost per request", "Cost_per_request", "cost_per_request"):
        if key in kpis:
            return kpis[key]
    return None

def run_one(experiment: int, instance: int, setting: int, _policy: str,
            features_version: str, model: str, realization: int):
    """Ejecuta una realización y devuelve el KPI 'Cost per request'."""
    stats = Stats()
    instantiated_settings = SIMULATION_SETTINGS[setting]()
    policy = POLICIES[_policy](instantiated_settings, features_version)

    # Cargar modelo si se indicó (no se escriben archivos)
    if model is not None and model != "None":
        model_path = os.path.join(TRAINING_DIR, str(experiment), str(instance), str(setting), 
                                  _policy, features_version, "models", f"{model}.json")
        policy.load_model(model_path)

    platform = TrainingPlatform(
        state_features_extractor=STATE_FEATURES_EXTRACTORS[features_version]()
    )

    platform.load_realization(realization_path(experiment, instance, realization))
    platform.simulate(instantiated_settings, stats, policy)

    kpis = stats.kpis_to_json()
    return _kpi_cost_per_request(kpis)

# --- Wrapper top-level para evitar lambda en Windows (pickling) ---
def _run_one_from_tuple(args_tuple):
    return run_one(*args_tuple)

def run_avg_cost(experiment, instance, setting, policy, features_version, model, first_realization, last_realization):
    args = [
        (experiment, instance, setting, policy, features_version, model, realization)
        for realization in range(first_realization, last_realization + 1)
    ]

    with ProcessPoolExecutor() as executor:
        results = list(executor.map(_run_one_from_tuple, args))

    costs = [c for c in results if c is not None]
    if not costs:
        return None
    
    #print(costs)
    return sum(costs) / len(costs)