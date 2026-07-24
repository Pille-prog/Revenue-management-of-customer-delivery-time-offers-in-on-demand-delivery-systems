#!/bin/bash

#SBATCH --partition=512x1024
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=damendieta@uc.cl

#SBATCH --job-name=test
#SBATCH --array=0-485%100

export OMP_NUM_THREADS=1

PARAMETERS_FILE=job_parameters/test_0.txt

EXPERIMENT=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $2}')
INSTANCE=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $3}')
SETTING=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $4}')
POLICY=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $5}')
FEATURES_VERSION=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $6}')
MODEL=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $7}')
FIRST_REALIZATION=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $8}')
LAST_REALIZATION=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $9}')

python test.py $EXPERIMENT $INSTANCE $SETTING $POLICY $FEATURES_VERSION $MODEL $FIRST_REALIZATION $LAST_REALIZATION
