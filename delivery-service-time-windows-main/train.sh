#!/bin/bash

#SBATCH --partition=512x1024
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=damendieta@uc.cl

#SBATCH --job-name=train
#SBATCH --array=0-215%108

export OMP_NUM_THREADS=1

PARAMETERS_FILE=job_parameters/train-0.txt

EXPERIMENT=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $2}')
INSTANCE=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $3}')
SETTING=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $4}')
POLICY=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $5}')
FEATURES_VERSION=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $6}')
NUM_EPISODES=$(cat ${PARAMETERS_FILE} | awk -v id=$SLURM_ARRAY_TASK_ID '$1==id {print $7}')

python train.py $EXPERIMENT $INSTANCE $SETTING $POLICY $FEATURES_VERSION $NUM_EPISODES
