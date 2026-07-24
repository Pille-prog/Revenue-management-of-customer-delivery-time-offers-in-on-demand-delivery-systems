import subprocess
import sys
import shutil
from pathlib import Path
from typing import Optional

def find_latest_model_file(dir_path: Path) -> Optional[str]:
    dir_path = Path(dir_path)

    if not dir_path.exists():
        raise FileNotFoundError(f"No existe el directorio: {dir_path}")

    max_number = -1
    best_model = None

    for file in dir_path.glob("*.json"):  # <-- cambio aquí
        try:
            n = int(file.stem)
            if n > max_number:
                max_number = n
                best_model = file.stem
        except ValueError:
            continue

    return best_model

def run(cmd: list[str], cwd: Optional[Path] = None):
    cmd = [str(c) for c in cmd]
    #print(f"Ejecutando: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=cwd)
    if result.returncode != 0:
        raise RuntimeError(f"Falló el comando: {' '.join(cmd)}")

BASE_DIR = Path(__file__).resolve().parent
PARENT_DIR = BASE_DIR.parent

def clean_folder(experiment, instance, setting, file_name):
    folder_dir = PARENT_DIR / file_name / str(experiment) / str(instance) / str(setting)
    if folder_dir.exists():
        shutil.rmtree(folder_dir)

def clean_folder_with_experiment_instance(experiment, instance, file_name):
    folder_dir = PARENT_DIR / file_name / str(experiment) / str(instance)
    if folder_dir.exists():
        shutil.rmtree(folder_dir)


def create_zip_archive(PARENT_DIR, experiment, instance, setting):
    excel_folder = PARENT_DIR / "excel" / str(experiment) / str(instance) / str(setting)
    zip_path = shutil.make_archive(str(excel_folder), 'zip', str(excel_folder))

if __name__ == "__main__":
    # ==== Parámetros comunes ====
    experiment = sys.argv[1]
    instance = sys.argv[2]

    # Realizations
    num_seeds = str(16000) #cte

    # Training
    setting = sys.argv[3]
    policy = "vfa" #cte
    features_version = "HardTW" #cte
    num_episodes = str(15000) #cte

    #Testing
    first_realization = str(15500) #cte
    last_realization = str(15999) #cte

    # ==== Paths ====
    generate_script = PARENT_DIR / "DSTW-input-files-main" / "generate_realizations.py"
    train_script = BASE_DIR / "train.py"
    test_script = BASE_DIR / "test.py"
    
    excel_script = BASE_DIR / "build_excel_files.py"
    summary_script = BASE_DIR / "build_summary_excel_files.py"
    #mean_errors_excel_script = BASE_DIR / "build_mean_errors_excel.py"
    #training_costs_script = BASE_DIR / "build_training_cost_files.py"
    #sensitivity_analysis_excel_script = BASE_DIR / "build_model_dataframes.py"

    # 1) Generar realizaciones
    run(
        [
            sys.executable, generate_script,
            experiment, instance, num_seeds
        ],
        cwd=generate_script.parent
    )

    # 2) Entrenar
    run([
        sys.executable, train_script,
        experiment, instance, setting, policy, features_version, num_episodes
    ])

    best_theta_dir = (
    PARENT_DIR
    / "training"
    / str(experiment)
    / str(instance)
    / str(setting)
    / policy
    / str(features_version)
    / "BestTheta"
)

    model = find_latest_model_file(best_theta_dir)

    # 3) Testear vfa
    run([
        sys.executable, test_script,
        experiment, instance, setting, policy, features_version, model,
        first_realization, last_realization
    ])
    
    # 4) Testear política semi-miope
    run([
        sys.executable, test_script,
        experiment, instance, setting, "semi-myopic", features_version, "None",
        first_realization, last_realization
    ])

    # 5) Build excel files of the testing results vfa
    run([
        sys.executable, str(excel_script),
        experiment, instance, setting, policy, features_version
    ])

    #6) Build excel files of the testing results semi-myopic
    run([
        sys.executable, str(excel_script),
        experiment, instance, setting, "semi-myopic", "None"
    ])

    # 7) Build summary excel files of the testing results
    run([
        sys.executable, str(summary_script),
        experiment, instance, setting
    ])
    #Limpiar datos que no se utilizan
    clean_folder(experiment, instance, setting, "training")
    clean_folder(experiment, instance, setting, "results")

    # 8) Comprimir carpeta de excel a zip
    create_zip_archive(PARENT_DIR, experiment, instance, setting)
    #Eliminar carpeta que no está comprimida
    clean_folder(experiment, instance, setting, "excel")
    
    if(experiment != "0"):
        clean_folder_with_experiment_instance(experiment, instance, "realizations")

    

    # 9) Build mean errors episode excel
    #run([
    #    sys.executable, str(mean_errors_excel_script),
    #    experiment, instance, setting, policy, features_version
    #])

    # 9) Build training costs files
    #run([
    #    sys.executable, str(training_costs_script),
    #    experiment, instance, setting, policy, features_version
    #])
    
    """
    # 9) Build Sensitivity Analysis excel files
    run([
        sys.executable, str(sensitivity_analysis_excel_script),
        experiment, instance, policy, features_version, setting
    ])
    """
    

    