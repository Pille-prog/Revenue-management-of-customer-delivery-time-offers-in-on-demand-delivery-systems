#!/bin/bash

# Nombre del trabajo
#SBATCH --job-name=build-last-model-dataframes

# Cola de trabajo
#SBATCH --partition=512x1024

# Reporte por correo
#SBATCH --mail-type=ALL
#SBATCH --mail-user=damendieta@uc.cl

# Solicitud de cpus
#SBATCH --ntasks=1

EXPERIMENT=10
FEATURES_VERSION="v8"
INSTANCES="0,11"  # inclusive
SETTINGS="1,1"  # inclusive
POLICIES="vfa-with-exploration,vfa-with-exploration-and-experience-replay"
MODEL=9999

python build_last_models_dataframe.py $EXPERIMENT $FEATURES_VERSION $INSTANCES $SETTINGS $POLICIES $MODEL
