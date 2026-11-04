#!/bin/bash
#
#SBATCH --job-name=stage_image_data_IMTM
#SBATCH --nodes=1
#SBATCH --time=24:00:00
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err

set -euo pipefail

base_path="${SLURM_SUBMIT_DIR}"
echo "Submit directory: $base_path"

env_path=/euopen/schmiedc/envs/ecbl-data-upload
echo "Python: $($env_path/bin/python --version)"

# Paths come from the config next to the notebook
config="$base_path/IMTM_config.json"
echo "Config: $config"
cat "$config"

notebook="01_stage_image_data.ipynb"

$env_path/bin/jupyter nbconvert \
  --to notebook \
  --execute "$base_path/$notebook" \
  --output "${notebook%.ipynb}_executed_${SLURM_JOB_ID}.ipynb" \
  --output-dir "$base_path/logs" \
  --ExecutePreprocessor.timeout=-1