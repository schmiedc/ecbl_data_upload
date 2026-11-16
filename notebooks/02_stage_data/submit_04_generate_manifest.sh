#!/bin/bash
#
#SBATCH --job-name=04_IMTM
#SBATCH --nodes=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=1-00:00:00
#SBATCH --output=/euopen/schmiedc/ecbl_data_upload/logs/%x_%j.out
#SBATCH --error=/euopen/schmiedc/ecbl_data_upload/logs/%x_%j.err

set -euo pipefail

base_path="${SLURM_SUBMIT_DIR}"
log_dir=/euopen/schmiedc/ecbl_data_upload/logs
cd "$base_path"                                   # notebooks read the config from the working directory
echo "Submit directory: $base_path"

env_path=/euopen/schmiedc/envs/ecbl-data-upload
export PATH="$env_path/bin:$PATH"                 # kernel uses the environment's Python
echo "Python: $(python --version)"

# Paths come from the config next to the notebook
config="$base_path/IMTM_config.json"
echo "Config: $config"
cat "$config"

notebook="04_generate_manifest_checker.ipynb"

jupyter nbconvert \
  --to notebook \
  --execute "$base_path/$notebook" \
  --output "${notebook%.ipynb}_executed_${SLURM_JOB_ID}.ipynb" \
  --output-dir "$log_dir" \
  --ExecutePreprocessor.timeout=-1

# Run after notebooks 01, 02 and 03 have finished:
# sbatch submit_04_generate_manifest_checker.sh
#
# Or chained to running jobs (starts only if all of them succeeded):
# sbatch --dependency=afterok:<02_job_id>:<03_array_job_id> submit_04_generate_manifest_checker.sh