from pathlib import Path
import os

# Obtener la ruta absoluta del directorio donde está este script
#BASE_DIR = os.path.dirname(os.path.abspath(__file__))
#EXPERIMENTS_DIR = os.path.join(BASE_DIR, 'experiments')
#PARAMETERS_DIR = os.path.join(BASE_DIR, 'parameters')
#REALIZATIONS_DIR = os.path.normpath(os.path.join(BASE_DIR, '..', 'realizations'))

BASE_DIR = Path(__file__).resolve().parent

EXPERIMENTS_DIR = BASE_DIR / "experiments"
PARAMETERS_DIR = BASE_DIR / "parameters"
REALIZATIONS_DIR = (BASE_DIR / ".." / "realizations").resolve()