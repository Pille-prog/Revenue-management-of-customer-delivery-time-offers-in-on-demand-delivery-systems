#!/bin/bash

#SBATCH --partition=512x1024
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=damendieta@uc.cl

#SBATCH --job-name=build_model_dataframes
#SBATCH --array=0-161

export OMP_NUM_THREADS=1

PARAMETERS_FILE=job_parameters/model-dataframes_0.txt

EXPERIMENT=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $2}')
INSTANCE=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $3}')
POLICY=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $4}')
FEATURES_VERSION=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $5}')
SETTING=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $6}')

python build_training_cost_files.py $EXPERIMENT $INSTANCE $POLICY $FEATURES_VERSION $SETTING 
