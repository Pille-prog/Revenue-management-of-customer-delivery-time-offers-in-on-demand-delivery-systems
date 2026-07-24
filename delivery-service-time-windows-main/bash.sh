#!/bin/bash

for experiment in {0..9}; do
  for instance in {0..9}; do
    
    if [ "$experiment" -eq 0 ]; then
      settings=(0 1 2)
    else
      settings=(1)
    fi

    for setting in "${settings[@]}"; do
      python run_all_experiment_pipeline.py "$experiment" "$instance" "$setting"
    done

  done
done