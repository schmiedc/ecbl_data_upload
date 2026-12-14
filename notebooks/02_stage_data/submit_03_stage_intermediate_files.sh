#!/bin/bash
#SBATCH --job-name=03_stage_intermediate_files
#SBATCH --nodes=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=6:00:00
#SBATCH --output=/euopen/schmiedc/ecbl_data_upload/logs/%x_%A_%a.out
#SBATCH --error=/euopen/schmiedc/ecbl_data_upload/logs/%x_%A_%a.err

set -euo pipefail

base_path="${SLURM_SUBMIT_DIR}"
log_dir=/euopen/schmiedc/ecbl_data_upload/logs
cd "$base_path"                                   # notebooks read the config from the working directory

env_path=/euopen/schmiedc/envs/ecbl-data-upload
export PATH="$env_path/bin:$PATH"                 # kernel uses the environment's Python

site="${1:?usage: sbatch --array=0-<N-1>%20 submit_03_stage_intermediate_files.sh <SITE>}"

# Paths come from the config next to the notebook
config="$base_path/${site}_config.json"
echo "Site: $site, task: $SLURM_ARRAY_TASK_ID"
echo "Config: $config"
cat "$config"
export STAGE_CONFIG="$config"                     # notebook reads this

notebook="03_stage_intermediate_files.ipynb"

jupyter nbconvert \
  --to notebook \
  --execute "$base_path/$notebook" \
  --output "${notebook%.ipynb}_${site}_executed_${SLURM_ARRAY_JOB_ID}_${SLURM_ARRAY_TASK_ID}.ipynb" \
  --output-dir "$log_dir" \
  --ExecutePreprocessor.timeout=-1

# Test with two plates:
# sbatch --job-name=03_MEDINA --array=0-1 submit_03_stage_intermediate_files.sh MEDINA
#
# All plates, at most 20 at a time (N = number of plates in the keyfile):
# sbatch --job-name=03_MEDINA --array=0-296%20 submit_03_stage_intermediate_files.sh MEDINA

# sbatch --array=0-296%5 submit_03_stage_intermediate_files.sh MEDINA