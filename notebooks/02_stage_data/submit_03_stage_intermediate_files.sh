#!/bin/bash
#SBATCH --job-name=03_IMTM
#SBATCH --nodes=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=6:00:00
#SBATCH --output=/euopen/schmiedc/ecbl_data_upload/logs/%x_%A_%a.out
#SBATCH --error=/euopen/schmiedc/ecbl_data_upload/logs/%x_%A_%a.err

set -euo pipefail

base_path="${SLURM_SUBMIT_DIR}"
log_dir=/euopen/schmiedc/ecbl_data_upload/logs
cd "$base_path"

env_path=/euopen/schmiedc/envs/ecbl-data-upload
export PATH="$env_path/bin:$PATH"

notebook="03_stage_intermediate_files.ipynb"

jupyter nbconvert \
  --to notebook \
  --execute "$base_path/$notebook" \
  --output "${notebook%.ipynb}_executed_${SLURM_ARRAY_JOB_ID}_${SLURM_ARRAY_TASK_ID}.ipynb" \
  --output-dir "$log_dir" \
  --ExecutePreprocessor.timeout=-1

# test submission command for array jobs
# sbatch --array=0-1 submit_03.sh

# submit command for array jobs with a maximum of 20 concurrent tasks
# sbatch --array=0-256%20 submit_03.sh